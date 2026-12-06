"""Docs 27 and 30: accounts, roles, ownership, the admin panel's API, the GPU queue.

Every test here turns accounts on; the rest of the suite runs with them off,
which is the default and must keep behaving as before.
"""

from __future__ import annotations

import asyncio
import io
import json
import re
import sqlite3
import threading
import time
import zipfile

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from app.auth import steam
from app.auth.deps import SESSION_COOKIE, is_public
from app.auth.scope import can_write, visible_matches
from app.auth.store import digest, users
from app.coach import tools
from app.core.config import settings
from app.main import app
from app.models.contracts import MatchStatus
from app.repositories.matches import repo
from app.services.gpu import GpuQueue, JobCancelled, QueueFull, gpu

PASSWORD = "correct horse battery"


@pytest.fixture()
def auth_on(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "auth_enabled", True)
    monkeypatch.setattr(settings, "signup", "invite")
    monkeypatch.setattr(settings, "traces_dir", tmp_path / "traces")
    monkeypatch.setattr(settings, "work_dir", tmp_path / "work")
    steam._used_nonces.clear()


def new_client() -> TestClient:
    return TestClient(app, base_url="http://localhost:3000/v1")


def register(c: TestClient, username: str, invite: str | None = None, status: int = 201) -> dict:
    r = c.post("/auth/register", json={"username": username, "password": PASSWORD, "inviteCode": invite})
    assert r.status_code == status, r.text
    return r.json()


def invite(admin: TestClient, role: str = "player") -> str:
    r = admin.post("/admin/invites", json={"count": 1, "role": role})
    assert r.status_code == 201, r.text
    return r.json()[0]["code"]


@pytest.fixture()
def people(analysed, auth_on):
    """(match id, player id, admin, alice who owns the match, bob, labeller)."""
    mid, pid = analysed
    admin = new_client()
    me = register(admin, "pawel")
    assert me["user"]["role"] == "admin"
    alice, bob, lab = new_client(), new_client(), new_client()
    a = register(alice, "alice", invite(admin))
    register(bob, "bob", invite(admin))
    register(lab, "partner", invite(admin, "labeller"))
    users().set_owner(mid, a["user"]["id"])
    return mid, pid, admin, alice, bob, lab


# --- sign-up, sign-in, sessions ---


def test_first_account_is_admin_then_invite_only(analysed, auth_on):
    anon = new_client()
    state = anon.get("/auth/me").json()
    assert state["authEnabled"] and state["needsSetup"] and state["user"] is None
    assert anon.get("/matches").status_code == 401
    admin = new_client()
    assert register(admin, "pawel")["user"]["role"] == "admin"
    register(new_client(), "stranger", status=403)
    code = invite(admin)
    register(new_client(), "friend", code)
    register(new_client(), "friend2", code, status=403)  # used once only


def test_login_lockout_and_hashed_sessions(analysed, auth_on):
    register(new_client(), "pawel")
    c = new_client()
    for _ in range(5):
        assert c.post("/auth/login", json={"username": "pawel", "password": "wrong password!"}).status_code == 401
    assert c.post("/auth/login", json={"username": "pawel", "password": PASSWORD}).status_code == 429

    other = new_client()
    register_again = other.post("/auth/login", json={"username": "PAWEL", "password": PASSWORD})
    assert register_again.status_code == 429  # the lock is per username, not per case
    token = next(iter(users().sessions()), None)
    assert token is not None
    with sqlite3.connect(repo.analysis.db_path) as conn:
        stored = [r[0] for r in conn.execute("SELECT token_hash FROM sessions")]
    assert all(len(h) == 64 for h in stored)


def test_logout_ends_the_session(analysed, auth_on):
    c = new_client()
    register(c, "pawel")
    assert c.get("/users/me").status_code == 200
    assert c.post("/auth/logout").status_code == 204
    assert c.get("/users/me").status_code == 401


def test_new_password_signs_out_other_devices(analysed, auth_on):
    laptop = new_client()
    register(laptop, "pawel")
    phone = new_client()
    assert phone.post("/auth/login", json={"username": "pawel", "password": PASSWORD}).status_code == 200
    r = laptop.patch("/users/me", json={"currentPassword": PASSWORD, "newPassword": "another long password"})
    assert r.status_code == 200, r.text
    assert laptop.get("/auth/me").json()["user"]["username"] == "pawel"
    assert phone.get("/auth/me").json()["user"] is None


def test_settings_say_whether_they_were_saved(analysed, auth_on):
    c = new_client()
    register(c, "pawel")
    assert c.get("/users/me/settings").json()["saved"] is False
    body = {"language": "pl", "playbackSpeed": 2, "explanationLength": "normal", "autoplayClips": True, "saved": False}
    assert c.put("/users/me/settings", json=body).json()["saved"] is True
    got = c.get("/users/me/settings").json()
    assert got["saved"] is True and got["language"] == "pl" and got["playbackSpeed"] == 2


def test_disabled_user_is_signed_out(people):
    _mid, _pid, admin, _alice, bob, _lab = people
    bob_id = bob.get("/users/me").json()["id"]
    assert admin.patch(f"/admin/users/{bob_id}", json={"disabled": True}).status_code == 200
    assert bob.get("/users/me").status_code == 401
    r = new_client().post("/auth/login", json={"username": "bob", "password": PASSWORD})
    assert r.status_code == 403


def test_the_last_admin_stays(people):
    _mid, _pid, admin, *_ = people
    me = admin.get("/users/me").json()
    r = admin.patch(f"/admin/users/{me['id']}", json={"role": "player"})
    assert r.status_code == 400


def test_reset_code(people):
    _mid, _pid, admin, _alice, bob, _lab = people
    bob_id = bob.get("/users/me").json()["id"]
    code = admin.post(f"/admin/users/{bob_id}/reset-code").json()["code"]
    c = new_client()
    assert c.post("/auth/password-reset", json={"code": code, "password": "a brand new password"}).status_code == 200
    assert bob.get("/users/me").status_code == 401  # old sessions end
    assert c.post("/auth/password-reset", json={"code": code, "password": "another new password"}).status_code == 400


# --- ownership: every match route, walked as another user ---


def _match_routes() -> list[tuple[str, str]]:
    from app.main import ROUTERS

    out = []
    for route in (r for router in ROUTERS for r in router.routes):
        if isinstance(route, APIRoute) and "{match_id}" in route.path and not route.path.startswith("/admin/"):
            for method in route.methods - {"HEAD"}:
                out.append((method, route.path))
    return sorted(out)


def test_other_users_cannot_reach_a_match(people):
    mid, pid, _admin, alice, bob, _lab = people
    routes = _match_routes()
    assert len(routes) > 30
    for method, path in routes:
        url = (
            path.replace("{match_id}", mid)
            .replace("{player_id}", pid)
            .replace("{round_id}", "r1")
            .replace("{round}", "1")
            .replace("{moment_id}", "m1")
            .replace("{clip_id}", "c1")
            .replace("{finding_id}", "F1")
            .replace("{bookmark_id}", "b1")
            .replace("{version_id}", "v1")
        )
        r = bob.request(method, url, json={})
        assert r.status_code in (403, 404), f"{method} {url} answered {r.status_code} to another user"
    assert alice.get(f"/matches/{mid}").status_code == 200


def _all_routes() -> list[tuple[str, str]]:
    from app.main import ROUTERS

    return sorted(
        (method, r.path) for router in ROUTERS for r in router.routes if isinstance(r, APIRoute) for method in r.methods - {"HEAD"}
    )


def test_every_route_needs_sign_in_and_admin_and_lab_need_the_role(people):
    *_, bob, _lab = people
    anon = new_client()
    routes = _all_routes()
    assert len(routes) > 100
    for method, path in routes:
        url = re.sub(r"\{[^}]+\}", "1", path)
        if not is_public(path):
            assert anon.request(method, url, json={}).status_code == 401, f"{method} {url} answered without sign-in"
        if path.startswith(("/admin/", "/lab/")):
            assert bob.request(method, url, json={}).status_code == 403, f"{method} {url} let a player in"


def test_every_read_answers_without_a_server_error(people, monkeypatch):
    """Walks every GET as the admin, so a response model that does not fit its data fails here, not in use."""
    mid, pid, admin, *_ = people
    monkeypatch.setattr(settings, "lab_enabled", True)
    skip = ("/auth/steam/", "/admin/backup", "/users/me/export", ".mp4", ".csv")
    for method, path in _all_routes():
        if method != "GET" or any(s in path for s in skip):
            continue
        url = re.sub(r"\{[^}]+\}", "1", path.replace("{match_id}", mid).replace("{player_id}", pid))
        r = admin.get(url, follow_redirects=False)
        assert r.status_code < 500, f"GET {url} answered {r.status_code}: {r.text[:300]}"


def test_matches_and_coach_are_scoped(people):
    mid, pid, _admin, alice, bob, _lab = people
    assert [m["id"] for m in alice.get("/matches").json()["items"]] == [mid]
    assert bob.get("/matches").json()["items"] == []
    assert [p["id"] for p in alice.get("/players").json()] == [pid]
    assert bob.get("/players").json() == []
    assert bob.get(f"/players/{pid}/progress").status_code == 404
    assert bob.post(f"/players/{pid}/ask", json={"question": "What do I do wrong?"}).status_code == 404


def test_lists_come_in_pages(people):
    mid, _pid, admin, alice, *_ = people
    page = admin.get("/admin/users?limit=2&offset=1").json()
    assert (len(page["items"]), page["total"], page["limit"], page["offset"]) == (2, 4, 2, 1)  # pawel, alice, bob, partner
    mine = alice.get("/matches?limit=1").json()
    assert [m["id"] for m in mine["items"]] == [mid] and mine["total"] == 1
    key = mine["items"][0]["map"].lower().removeprefix("de_")
    assert alice.get(f"/matches?map=de_{key.upper()}").json()["total"] == 1  # the map filter ignores case and de_
    assert alice.get("/matches?map=Nuke").json() == {"items": [], "total": 0, "limit": 48, "offset": 0}
    assert alice.get("/matches?limit=0").status_code == 422
    alice_id = alice.get("/users/me").json()["id"]
    assert [m["id"] for m in admin.get(f"/admin/matches?owner={alice_id}").json()["items"]] == [mid]
    assert admin.get("/admin/matches?owner=nobody").json()["total"] == 0
    assert admin.get("/admin/audit?limit=1").json()["limit"] == 1


def test_labeller_reads_but_does_not_write(people):
    mid, pid, _admin, _alice, bob, lab = people
    assert lab.get(f"/matches/{mid}").status_code == 200
    assert lab.post(f"/matches/{mid}/bookmarks", json={"round": 1, "t": 2, "note": "x"}).status_code == 404
    assert lab.get("/admin/overview").status_code == 403
    settings_lab = settings.lab_enabled
    try:
        settings.lab_enabled = True
        assert lab.get("/lab/traces").status_code == 200
        assert bob.get("/lab/traces").status_code == 403
        assert lab.post("/lab/dataset/export").status_code == 403
    finally:
        settings.lab_enabled = settings_lab


def test_players_cannot_open_the_admin_panel(people):
    *_, bob, _lab = people
    for path in ("/admin/overview", "/admin/users", "/admin/settings", "/admin/audit", "/admin/backup"):
        assert bob.get(path).status_code == 403


def test_csrf_origin_check(people):
    mid, _pid, _admin, alice, *_ = people
    r = alice.post(f"/matches/{mid}/bookmarks", json={"round": 1, "t": 2, "note": "hi"}, headers={"Origin": "https://evil.example"})
    assert r.status_code == 403
    r = alice.post(f"/matches/{mid}/bookmarks", json={"round": 1, "t": 2, "note": "hi"}, headers={"Origin": "http://localhost:3000"})
    assert r.status_code == 201


# --- the user's own data ---


def test_rename_feedback_progress_and_history(people):
    mid, pid, _admin, alice, *_ = people
    assert alice.patch(f"/matches/{mid}", json={"title": "Scrim vs Ajax"}).status_code == 200
    assert alice.get("/matches").json()["items"][0]["title"] == "Scrim vs Ajax"
    assert alice.post(f"/matches/{mid}/feedback", json={"target": "m1", "verdict": "useful"}).status_code == 204
    assert alice.post(f"/matches/{mid}/feedback", json={"target": "m1", "verdict": "not_right", "note": "wrong round"}).status_code == 204
    fb = alice.get(f"/matches/{mid}/feedback").json()
    assert [(f["target"], f["verdict"]) for f in fb] == [("m1", "not_right")]
    assert alice.post(f"/matches/{mid}/progress", json={"momentId": "m2", "t": 12.5}).status_code == 204
    assert alice.get(f"/matches/{mid}/progress").json()[0]["momentId"] == "m2"
    with alice.stream("POST", f"/matches/{mid}/players/{pid}/ask", json={"question": "Why did I die?"}) as r:
        body = "".join(r.iter_text())
    assert "event: answer" in body
    history = alice.get(f"/matches/{mid}/asks").json()
    assert history[-1]["question"] == "Why did I die?" and history[-1]["answer"]
    assert alice.get("/users/me/progress").status_code == 200


def test_export_and_delete_account(people):
    mid, _pid, admin, alice, *_ = people
    r = alice.get("/users/me/export")
    assert r.status_code == 200
    names = zipfile.ZipFile(io.BytesIO(r.content)).namelist()
    assert {"account.json", "matches.json", "ask.json", "feedback.json"} <= set(names)
    assert alice.request("DELETE", "/users/me", json={"confirm": "nope"}).status_code == 400
    assert alice.request("DELETE", "/users/me", json={"confirm": "alice"}).status_code == 204
    assert repo.get(mid) is None
    assert not (repo.matches_dir / mid).exists()
    assert "alice" not in [u["username"] for u in admin.get("/admin/users").json()["items"]]


def test_ask_history_does_not_rebind_old_finding_ids_after_reanalysis(people):
    from app.auth.store import users
    mid, pid, _admin, alice, *_ = people
    response = alice.post(f'/matches/{mid}/players/{pid}/ask', json={'question':'What happened?'})
    assert 'event: answer' in response.text
    [saved] = alice.get(f'/matches/{mid}/asks').json()
    assert saved['evidenceVersion']
    with repo.analysis._connect() as con:
        row = con.execute('SELECT finding_id,json FROM findings WHERE match_id=? AND player_id=? LIMIT 1', (mid,pid)).fetchone()
        value = json.loads(row[1]); value['summary'] = 'A different observation after reanalysis.'
        con.execute('UPDATE findings SET json=? WHERE match_id=? AND player_id=? AND finding_id=?', (json.dumps(value),mid,pid,row[0]))
    assert alice.get(f'/matches/{mid}/asks').json() == []
    assert users().asks(saved['userId'], mid)[0]['id'] == saved['id']  # Export/history retains it.
    users().add_ask(saved['userId'],mid,pid,'Legacy question','Unversioned answer',['F1'],'agent','en')
    assert alice.get(f'/matches/{mid}/asks').json() == []


def test_ask_rejects_answer_if_analysis_changes_while_it_runs(people, monkeypatch):
    mid, pid, _admin, alice, *_ = people
    versions = iter(['before-reanalysis', 'after-reanalysis'])
    monkeypatch.setattr('app.api.v1.coach.answer_evidence_version', lambda *args: next(versions))
    response = alice.post(f'/matches/{mid}/players/{pid}/ask', json={'question':'What happened?'})
    assert 'event: error' in response.text and 'analysis changed' in response.text
    assert 'event: answer' not in response.text


def test_how_to_answer_survives_an_analysis_running_in_the_background(people, monkeypatch):
    from app.coach.jobs import AskOutcome
    mid, pid, _admin, alice, *_ = people
    versions = iter(['before-reanalysis', 'after-reanalysis'])
    monkeypatch.setattr('app.api.v1.coach.answer_evidence_version', lambda *args: next(versions, 'later'))

    class Jobs:
        async def ask(self, *args, **kwargs):
            return AskOutcome('Crossfire Ramp from two angles [K12345].', ['K12345'], 'agent')

    monkeypatch.setattr('app.processing.pipeline.coach_jobs', lambda repo: Jobs())
    response = alice.post(f'/matches/{mid}/players/{pid}/ask', json={'question': 'How do I hold B site?'})
    assert 'event: answer' in response.text and 'analysis changed' not in response.text


def test_coach_page_history_maps_its_match_refs(people, monkeypatch):
    from app.coach.jobs import AskOutcome
    mid, pid, _admin, alice, *_ = people

    class Jobs:
        async def ask_across(self, *args, **kwargs):
            return AskOutcome('You die early on A [M1:F1].', ['M1:F1'], 'agent')

    monkeypatch.setattr('app.processing.pipeline.coach_jobs', lambda repo: Jobs())
    assert 'event: answer' in alice.post(f'/players/{pid}/ask', json={'question': 'Where do I die?'}).text
    [row] = alice.get(f'/players/{pid}/asks').json()
    assert row['matches'] == {'M1': mid}


def test_coach_page_answer_survives_another_match_analysed_meanwhile(people, monkeypatch):
    from app.coach import evidence
    from app.coach.jobs import AskOutcome
    mid, pid, _admin, alice, *_ = people
    refs = {'M1': mid}
    monkeypatch.setattr(evidence, 'player_match_refs', lambda player_id: dict(refs))
    change = {}

    class Jobs:
        async def ask_across(self, *args, **kwargs):
            refs.update(change)  # what finishes analysing while the coach writes
            return AskOutcome('You die early on A [M1:F1].', ['M1:F1'], 'agent')

    monkeypatch.setattr('app.processing.pipeline.coach_jobs', lambda repo: Jobs())
    change['M2'] = 'match-analysed-meanwhile'
    text = alice.post(f'/players/{pid}/ask', json={'question': 'Where do I die?'}).text
    assert 'event: answer' in text and 'analysis changed' not in text
    change['M1'] = 'match-renumbered'  # the cited match itself changed: the answer must still be refused
    text = alice.post(f'/players/{pid}/ask', json={'question': 'Where do I die?'}).text
    assert 'analysis changed' in text and 'event: answer' not in text


def test_a_stopped_question_frees_the_ask_and_is_not_saved(monkeypatch):
    """Stop then ask again: the next question queues behind the abandoned one instead of a 429."""
    from types import SimpleNamespace

    from app.api.v1 import coach as routes
    from app.coach.jobs import AskOutcome

    saved: list[str] = []
    monkeypatch.setattr(routes, "users", lambda: SimpleNamespace(add_ask=lambda _u, _m, _p, q, *a, **k: saved.append(q)))
    monkeypatch.setattr(routes, "answer_evidence_version", lambda *args: "v")

    class Client:
        def __init__(self, gone: bool) -> None:
            self.gone = gone

        async def is_disconnected(self) -> bool:
            return self.gone

    def job(question: str) -> routes.AskJob:
        return routes.AskJob("ask_across", {"id": "u-stop"}, None, "p1", question, "en", "v")

    async def scenario() -> None:
        model_busy = asyncio.Event()

        async def slow(on_step):
            await on_step({"tool": "player_history", "ms": 1, "error": None})
            await model_busy.wait()  # the model call in flight
            await on_step({"tool": "search_knowledge", "ms": 1, "error": None})
            return AskOutcome("Never sent [K1].", ["K1"], "agent")

        async def quick(on_step):
            return AskOutcome("Second answer [K1].", ["K1"], "agent")

        first = routes._ask_stream(slow, "t", job=job("first"), request=Client(gone=True)).body_iterator
        assert "event: step" in await first.__anext__()
        await first.aclose()  # the browser stopped the fetch
        assert not gpu.has_ask("u-stop")

        second = routes._ask_stream(quick, "t", job=job("second"), request=Client(gone=False)).body_iterator
        answer = asyncio.ensure_future(second.__anext__())
        await asyncio.sleep(0.4)
        assert not answer.done()  # queued behind the abandoned job, which still holds the GPU
        model_busy.set()
        assert "Second answer" in await asyncio.wait_for(answer, 5)
        await second.aclose()

    asyncio.run(scenario())
    assert saved == ["second"]
    assert not gpu.snapshot()["running"]


def test_a_slow_answer_keeps_its_stream_alive(people, monkeypatch):
    import asyncio

    from app.coach.jobs import AskOutcome
    mid, pid, _admin, alice, *_ = people
    monkeypatch.setattr('app.api.v1.coach.ASK_HEARTBEAT_S', 1)

    class Jobs:
        async def ask(self, *args, **kwargs):
            await asyncio.sleep(2.5)
            return AskOutcome('Crossfire Ramp from two angles [K12345].', ['K12345'], 'agent')

    monkeypatch.setattr('app.processing.pipeline.coach_jobs', lambda repo: Jobs())
    response = alice.post(f'/matches/{mid}/players/{pid}/ask', json={'question': 'How do I hold B site?'})
    assert ': keep-alive' in response.text and 'event: answer' in response.text


def test_ask_history_is_bound_to_knowledge_sources_too(people, monkeypatch, tmp_path):
    from app.rag.index import KnowledgeIndex
    mid, pid, _admin, alice, *_ = people
    sources = tmp_path / 'sources'
    sources.mkdir()
    document = sources / 'principle.md'
    document.write_text('## Trading\n\nProximity alone does not prove an opportunity.')
    index = KnowledgeIndex(tmp_path / 'knowledge-history.db', sources)
    monkeypatch.setattr('app.coach.evidence.default_index', lambda: index)
    assert 'event: answer' in alice.post(f'/matches/{mid}/players/{pid}/ask', json={'question':'What happened?'}).text
    assert len(alice.get(f'/matches/{mid}/asks').json()) == 1
    document.write_text('## Visibility\n\nSight lines need evidence.\n\n## Trading\n\nProximity needs context.')
    assert alice.get(f'/matches/{mid}/asks').json() == []


def test_share_link(people, monkeypatch):
    mid, _pid, _admin, alice, *_ = people
    assert alice.post(f"/matches/{mid}/share").status_code == 404  # off by default
    monkeypatch.setattr(settings, "share_links", True)
    token = alice.post(f"/matches/{mid}/share").json()["token"]
    view = new_client().get(f"/shared/{token}").json()
    assert view["moments"] and "steam" not in str(view).lower()
    assert alice.delete(f"/matches/{mid}/share").status_code == 204
    assert new_client().get(f"/shared/{token}").status_code == 404


def test_shared_replay_stays_in_its_match(people, monkeypatch):
    from app.main import ROUTERS

    mid, _pid, _admin, alice, *_ = people
    monkeypatch.setattr(settings, "share_links", True)
    token = alice.post(f"/matches/{mid}/share").json()["token"]
    anon = new_client()

    view = anon.get(f"/shared/{token}").json()
    assert view["findings"] and view["roundStats"] and view["playerId"] == view["roundStats"][0]["playerId"]
    rounds = anon.get(f"/shared/{token}/rounds").json()
    assert [r["id"] for r in rounds] == [r["id"] for r in alice.get(f"/matches/{mid}/rounds").json()]
    assert all(r["clip"] is None for r in rounds)
    replay = anon.get(f"/shared/{token}/rounds/{rounds[0]['id']}/replay")
    assert replay.status_code == 200 and replay.json()["samples"] and replay.json()["matchId"] == "shared"
    # Names only: no SteamID anywhere in what a link opens
    assert not re.search(r"7656119\d{10}", view.__repr__() + rounds.__repr__() + replay.text)

    # Nothing beyond the token's match: unknown rounds, match ids and other paths are refused
    assert anon.get(f"/shared/{token}/rounds/r999/replay").status_code == 404
    assert anon.get(f"/shared/{mid}/rounds").status_code == 404
    assert anon.get(f"/shared/{token}/matches/{mid}/rounds").status_code == 404
    shared = [r for router in ROUTERS for r in router.routes if isinstance(r, APIRoute) and r.path.startswith("/shared/")]
    assert all(r.methods <= {"GET", "HEAD"} and "{match_id}" not in r.path and "{player_id}" not in r.path for r in shared)

    # A revoked token answers like an unknown one
    unknown = anon.get("/shared/not-a-token/rounds")
    assert alice.delete(f"/matches/{mid}/share").status_code == 204
    revoked = anon.get(f"/shared/{token}/rounds/{rounds[0]['id']}/replay")
    assert revoked.status_code == unknown.status_code == 404 and revoked.json() == unknown.json()
    assert anon.get(f"/shared/{token}/rounds").status_code == 404


def test_shared_review_carries_only_the_review_and_no_steam_id_in_text(people, monkeypatch):
    from app.models.contracts import MomentExplanation

    mid, pid, _admin, alice, *_ = people
    monkeypatch.setattr(settings, "share_links", True)
    stranger = "76561190000000001"  # not in the roster
    moment = repo.analysis.moments(mid, pid)[0].id
    texts = {moment: f"Traded by {pid}.", "summary": f"Lost a duel to {stranger}.", "wrapup": "Keep it up.",
             "r3": "The owner asked about round 3.", "w2:24.5-34.5": "A window the owner bookmarked."}
    for target, text in texts.items():
        repo.analysis.save_explanation(mid, pid, MomentExplanation(target=target, lang="en", text=text, source="template"))
    # A player missing from the analysis roster is named by SteamID in the finding templates
    real = repo.analysis.findings
    monkeypatch.setattr(repo.analysis, "findings", lambda m, p: [f.model_copy(update={"summary": f"Killed by {pid}"}) for f in real(m, p)])
    token = alice.post(f"/matches/{mid}/share").json()["token"]

    r = new_client().get(f"/shared/{token}")
    view, me = r.json(), r.json()["playerId"]
    # Picked moments, summary and wrap-up only: no on-demand rounds or bookmark windows
    assert {moment, "summary", "wrapup"} <= set(view["explanations"]) <= {m["id"] for m in view["moments"]} | {"summary", "wrapup"}
    assert view["explanations"][moment] == f"Traded by {me}." and view["explanations"]["summary"] == "Lost a duel to unknown."
    assert view["findings"][0]["summary"] == f"Killed by {me}"
    assert not re.search(r"7656119\d{10}", r.text)


# --- admin panel API ---


def test_admin_settings_apply_without_restart(people, monkeypatch):
    admin = people[2]
    monkeypatch.setattr(settings, "coach_max_steps", settings.coach_max_steps)
    r = admin.put("/admin/settings/coach_max_steps", json={"value": 3})
    assert r.status_code == 200 and settings.coach_max_steps == 3
    assert admin.put("/admin/settings/coach_tools", json={"value": "carrier pigeon"}).status_code == 400
    assert admin.put("/admin/settings/auth_enabled", json={"value": False}).status_code == 400
    rows = {s["key"]: s for s in admin.get("/admin/settings").json()["runtime"]}
    assert rows["coach_max_steps"]["source"] == "admin"
    assert admin.delete("/admin/settings/coach_max_steps").status_code == 200
    actions = [a["action"] for a in admin.get("/admin/audit").json()["items"]]
    assert "admin.setting" in actions and "admin.setting_reset" in actions


def test_admin_overview_jobs_storage_and_matches(people):
    mid, _pid, admin, *_ = people
    ov = admin.get("/admin/overview").json()
    assert ov["counts"]["users"] == 4 and ov["counts"]["matches"] >= 1
    assert "gpu" in admin.get("/admin/jobs").json()
    assert admin.get("/admin/storage").json()["folders"]
    rows = admin.get("/admin/matches").json()["items"]
    assert any(r["id"] == mid and r["ownerName"] == "alice" for r in rows)
    assert admin.get("/admin/model").status_code == 200


def test_admin_deletes_a_match(people):
    mid, _pid, admin, alice, *_ = people
    assert admin.delete(f"/admin/matches/{mid}").status_code == 204
    assert alice.get(f"/matches/{mid}").status_code == 404
    assert not (repo.matches_dir / mid).exists()


def test_a_processing_match_cannot_be_deleted(people):
    """The running job would write it back after the delete (audit 22 Nov #9)."""
    mid, _pid, admin, alice, *_ = people
    repo.set_status(mid, MatchStatus.explaining)
    assert alice.delete(f"/matches/{mid}").status_code == 409
    assert admin.delete(f"/admin/matches/{mid}").status_code == 409
    assert repo.get(mid) is not None
    repo.set_status(mid, MatchStatus.complete)
    assert alice.delete(f"/matches/{mid}").status_code == 204


def test_backup_and_restore(people):
    _mid, _pid, admin, *_ = people
    r = admin.get("/admin/backup")
    assert r.status_code == 200
    assert "matches.db" in zipfile.ZipFile(io.BytesIO(r.content)).namelist()
    r2 = admin.post("/admin/backup/restore", files={"file": ("b.zip", io.BytesIO(r.content), "application/zip")})
    assert r2.status_code == 200 and r2.json()["restart"] is True
    bad = admin.post("/admin/backup/restore", files={"file": ("b.zip", io.BytesIO(b"not a zip"), "application/zip")})
    assert bad.status_code == 400


def test_study_export_is_pseudonymous(people):
    mid, _pid, admin, alice, *_ = people
    alice.post(f"/matches/{mid}/feedback", json={"target": "m1", "verdict": "useful"})
    csv = admin.get("/admin/study/export.csv").text
    assert "feedback" in csv and "alice" not in csv


def test_read_tokens_cannot_write(people):
    mid, _pid, admin, *_ = people
    token = admin.post("/admin/tokens", json={"name": "LM Studio", "scope": "read"}).json()["token"]
    bare = TestClient(app, base_url="http://testserver/v1")
    headers = {"Authorization": f"Bearer {token}"}
    assert bare.get("/matches", headers=headers).status_code == 200
    assert bare.post(f"/matches/{mid}/bookmarks", json={"round": 1, "t": 1, "note": "x"}, headers=headers).status_code == 403
    tid = next(t["id"] for t in admin.get("/admin/security").json()["tokens"])
    assert admin.delete(f"/admin/tokens/{tid}").status_code == 204
    assert bare.get("/matches", headers=headers).status_code == 401


# --- coach scope (A04) and MCP ---


def test_coach_tools_follow_the_scope(analysed):
    mid, pid = analysed
    assert tools.list_matches(player_id=pid)["playerMatches"]
    token = visible_matches.set(frozenset())
    try:
        assert "error" in tools.list_matches(player_id=pid)
        assert "error" in tools.list_rounds(match_id=mid, player_id=pid)
    finally:
        visible_matches.reset(token)
    token = can_write.set(False)
    try:
        assert "only read" in tools.request_clip(match_id=mid, player_id=pid, round=1, t0=0, t1=5)["error"]
    finally:
        can_write.reset(token)


def test_mcp_http_needs_a_token(auth_on, analysed):
    from app.coach.mcp_http import http_app

    c = TestClient(http_app())
    assert c.post("/mcp", json={}).status_code == 401


# --- Steam (A02) ---


class FakeSteam:
    def __init__(self, valid: bool = True) -> None:
        self.valid = valid

    def post(self, url, data):  # noqa: ANN001, ANN201
        class R:
            text = f"ns:http://specs.openid.net/auth/2.0\nis_valid:{'true' if self.valid else 'false'}\n"

        return R()


def _callback_params(start: str, steam_id: str = "76561198000000001", nonce: str = "2026-09-27T10:00:00Zabc") -> dict:
    from urllib.parse import parse_qs, urlsplit

    q = {k: v[0] for k, v in parse_qs(urlsplit(start).query).items()}
    ret = q["openid.return_to"]
    state = parse_qs(urlsplit(ret).query)["state"][0]
    claimed = f"https://steamcommunity.com/openid/id/{steam_id}"
    return {
        "state": state,
        "openid.mode": "id_res",
        "openid.return_to": ret,
        "openid.claimed_id": claimed,
        "openid.identity": claimed,
        "openid.response_nonce": nonce,
        "openid.sig": "x",
        "openid.signed": "x",
    }


def test_steam_callback_checks(auth_on):
    base = "http://localhost:3000"
    params = _callback_params(steam.start_url(base, "/", None, None))
    sid, pending = steam.verify_callback(base, params, FakeSteam())
    assert sid == "76561198000000001" and pending.next_path == "/"
    with pytest.raises(steam.SteamError):  # the state is used up
        steam.verify_callback(base, params, FakeSteam())
    p2 = _callback_params(steam.start_url(base, "/", None, None), nonce="n2")
    with pytest.raises(steam.SteamError):
        steam.verify_callback(base, {**p2, "openid.claimed_id": "https://evil.example/id/1"}, FakeSteam())
    p3 = _callback_params(steam.start_url(base, "/", None, None), nonce="n3")
    with pytest.raises(steam.SteamError):
        steam.verify_callback(base, {**p3, "openid.return_to": "https://evil.example/cb"}, FakeSteam())
    p4 = _callback_params(steam.start_url(base, "/", None, None), nonce="n4")
    with pytest.raises(steam.SteamError):
        steam.verify_callback(base, p4, FakeSteam(valid=False))
    p5 = _callback_params(steam.start_url(base, "/", None, None), nonce="2026-09-27T10:00:00Zabc")
    with pytest.raises(steam.SteamError):  # a nonce is used once
        steam.verify_callback(base, p5, FakeSteam())


def test_steam_sign_up_and_auto_pick(analysed, auth_on, monkeypatch):
    from app.processing import pipeline as pipe_mod

    mid, pid = analysed
    real_verify = steam.verify_callback
    monkeypatch.setattr(steam, "verify_callback", lambda base, params: real_verify(base, params, FakeSteam()))
    c = new_client()
    start = c.get("/auth/steam/start", follow_redirects=False).headers["location"]
    r = c.get("/auth/steam/callback", params=_callback_params(start, steam_id=pid, nonce="auto"), follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/welcome"
    me = c.get("/users/me").json()
    assert me["role"] == "admin" and me["steamId"] == pid
    # A06: the linked SteamID is in the demo, so the player is picked without asking
    users().set_owner(mid, me["id"])
    repo.set_status(mid, pipe_mod.MatchStatus.awaiting_player)
    repo.analysis.forget_match(mid)
    pipe_mod.pipeline._auto_pick(mid)
    assert repo.analysis.get_player(mid) == pid


# --- the GPU queue (AD06) ---


def test_gpu_queue_runs_one_at_a_time_and_cancels():
    q = GpuQueue()
    order: list[str] = []
    started = threading.Event()

    def first() -> None:
        with q.slot("select", match_id="a"):
            started.set()
            time.sleep(0.3)
            order.append("first")

    def second() -> None:
        with q.slot("explain", match_id="b"):
            order.append("second")

    t1 = threading.Thread(target=first)
    t1.start()
    started.wait()
    t2 = threading.Thread(target=second)
    t2.start()
    time.sleep(0.05)
    snap = q.snapshot()
    assert len(snap["running"]) == 1 and len(snap["waiting"]) == 1
    t1.join()
    t2.join()
    assert order == ["first", "second"]

    async def asks() -> None:
        async with q.aslot("ask", user_id="u1"):
            with pytest.raises(QueueFull):
                async with q.aslot("ask", user_id="u1"):
                    pass

    asyncio.run(asks())

    hold = threading.Event()
    release = threading.Event()

    def holder() -> None:
        with q.slot("select"):
            hold.set()
            release.wait()

    th = threading.Thread(target=holder)
    th.start()
    hold.wait()
    errors: list[Exception] = []

    def waiter() -> None:
        try:
            with q.slot("explain"):
                pass
        except JobCancelled as exc:
            errors.append(exc)

    tw = threading.Thread(target=waiter)
    tw.start()
    time.sleep(0.05)
    job_id = q.snapshot()["waiting"][0]["id"]
    assert q.cancel(job_id)
    tw.join(timeout=3)
    release.set()
    th.join()
    assert errors and q.snapshot()["finished"][0]["state"] in ("cancelled", "done")


def test_on_demand_coach_text_uses_the_gpu_queue(analysed):
    """Explain and review routes share the pipeline's one GPU slot (audit 22 Nov #11)."""
    mid, pid = analysed
    c, base = new_client(), f"/matches/{mid}/players/{pid}"
    assert c.get(f"{base}/moments/m1/explanation").status_code == 200
    assert c.post(f"{base}/rounds/2/explanation", json={}).status_code == 200
    assert c.get(f"{base}/review/summary").status_code == 200
    assert c.get(f"{base}/review/wrap-up").status_code == 200
    kinds = sorted(j["kind"] for j in gpu.snapshot()["finished"] if j["matchId"] == mid)
    assert kinds == ["explain", "explain_round", "review", "review"]


def test_session_token_is_not_stored_in_plain_text(analysed, auth_on):
    c = new_client()
    register(c, "pawel")
    raw = c.cookies.get(SESSION_COOKIE)
    with sqlite3.connect(repo.analysis.db_path) as conn:
        rows = [r[0] for r in conn.execute("SELECT token_hash FROM sessions")]
    assert raw not in rows and digest(raw) in rows
