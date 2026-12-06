"""Every practice plan written is kept; the Plan tab lists the earlier ones."""

from __future__ import annotations

import json
import sqlite3

from fastapi.testclient import TestClient

from app.main import app
from app.repositories.extras import ExtrasRepository, extras
from tests.coach.test_accounts import auth_on, people  # noqa: F401 - the fixtures are used by name

client = TestClient(app, base_url="http://testserver/v1")


def history_rows(pid: str) -> int:
    with sqlite3.connect(extras().db_path) as conn:
        return conn.execute("SELECT COUNT(*) FROM plan_history WHERE player_id = ?", (pid,)).fetchone()[0]


def test_new_plan_keeps_the_old_one_and_ticks_add_nothing(analysed):
    _mid, pid = analysed
    first = client.get(f"/players/{pid}/plan?lang=en").json()
    assert client.get(f"/players/{pid}/plan/history?lang=en").json() == []
    assert history_rows(pid) == 1

    client.put(f"/players/{pid}/plan/items/{first['items'][0]['detector']}?lang=en", json={"done": True})
    assert history_rows(pid) == 1

    second = client.post(f"/players/{pid}/plan?lang=en").json()
    third = client.post(f"/players/{pid}/plan?lang=en").json()
    earlier = client.get(f"/players/{pid}/plan/history?lang=en").json()
    assert [p["createdAt"] for p in earlier] == [second["createdAt"], first["createdAt"]]
    assert third["createdAt"] not in {p["createdAt"] for p in earlier}
    assert earlier[1]["text"] == first["text"] and earlier[1]["items"][0]["detector"] == first["items"][0]["detector"]
    assert not earlier[1]["items"][0]["done"]  # as saved, read-only
    assert client.get(f"/players/{pid}/plan/history?lang=pl").json() == []
    assert client.get("/players/nobody/plan/history").status_code == 404


def test_backfill_copies_the_current_plan_once(tmp_path):
    db = tmp_path / "matches.db"
    plan = {"playerId": "p1", "lang": "en", "text": "Old", "citations": [], "source": "template", "items": [],
            "createdAt": "2026-11-20T10:00:00+00:00"}
    with sqlite3.connect(db) as conn:  # a database from before the history table
        conn.execute("CREATE TABLE plans (player_id TEXT NOT NULL, lang TEXT NOT NULL, created_at TEXT NOT NULL, "
                     "json TEXT NOT NULL, PRIMARY KEY (player_id, lang))")
        conn.execute("INSERT INTO plans VALUES ('p1', 'en', '2026-11-20T10:00:01+00:00', ?)", (json.dumps(plan),))
    store = ExtrasRepository(db)
    ExtrasRepository(db)  # the next start
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT player_id, lang, created_at FROM plan_history").fetchall() == [
            ("p1", "en", "2026-11-20T10:00:01+00:00")
        ]
    assert store.plan("p1", "en")["text"] == "Old" and store.earlier_plans("p1", "en") == []

    store.save_plan("p1", "en", {**plan, "text": "New"})
    [old] = store.earlier_plans("p1", "en")
    assert old == plan


def test_earlier_plans_are_scoped(people):
    _mid, pid, _admin, alice, bob, _lab = people
    alice.get(f"/players/{pid}/plan?lang=en")
    alice.post(f"/players/{pid}/plan?lang=en")
    assert len(alice.get(f"/players/{pid}/plan/history?lang=en").json()) == 1
    assert bob.get(f"/players/{pid}/plan/history?lang=en").status_code == 404
