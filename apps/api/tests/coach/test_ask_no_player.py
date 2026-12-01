"""Coach page Ask before the user has an analysed match, and the map and round of cited findings."""

from __future__ import annotations

import asyncio

from app.coach.agent import TraceWriter
from app.coach.backends import InProcessTools
from app.coach.jobs import ADD_MATCH_SENTENCE, AskOutcome, CoachJobs
from app.coach.llm_client import MockLLMClient
from app.models.contracts import CoachAskRequest
from app.rag.index import default_index
from app.repositories.matches import repo
from tests.coach.test_accounts import auth_on, new_client, people  # noqa: F401 - the fixtures are used by name


def _jobs(responses, tmp_path) -> tuple[CoachJobs, MockLLMClient]:
    llm = MockLLMClient(responses)
    return CoachJobs(repo, llm=llm, tools_factory=InProcessTools, traces=TraceWriter(tmp_path / "traces")), llm


def test_how_to_with_no_player_gets_cards_and_a_cited_answer(analysed, tmp_path):
    q = "How do I entry on Ancient?"
    first, second = default_index().search(q, k=5)[:2]
    answer = f"1. Go in with a teammate right behind you [{first.id}].\n2. Use the utility your team throws [{second.id}]."
    jobs, llm = _jobs([answer], tmp_path)
    out = asyncio.run(jobs.ask_across(None, CoachAskRequest(question=q, language="en")))
    assert out.source == "agent", out.errors
    assert {first.id, second.id} <= set(out.citations)
    prompt = llm.requests[0]["messages"][1]["content"]
    assert "no analysed matches yet" in prompt and "Knowledge cards for the question" in prompt
    assert {t["function"]["name"] for t in llm.requests[0]["tools"]} == {"search_knowledge"}


def test_own_play_with_no_player_gets_the_add_a_match_sentence(analysed, tmp_path):
    for lang, q in (("en", "What do I do wrong on Anubis?"), ("pl", "Co robię źle na Anubisie?")):
        jobs, llm = _jobs([ADD_MATCH_SENTENCE[lang]], tmp_path)
        out = asyncio.run(jobs.ask_across(None, CoachAskRequest(question=q, language=lang)))
        assert out.source == "agent", out.errors
        assert out.answer == ADD_MATCH_SENTENCE[lang]
        assert ADD_MATCH_SENTENCE[lang] in llm.requests[0]["messages"][1]["content"]


def test_no_player_route_for_a_signed_in_user_without_matches(people, monkeypatch):
    _mid, _pid, _admin, _alice, bob, _lab = people
    seen = []

    class Jobs:
        async def ask_across(self, player_id, body, on_step=None):
            seen.append(player_id)
            return AskOutcome("Trade your entry [K1].", ["K1"], "agent")

    monkeypatch.setattr("app.api.routes.pipeline_module.coach_jobs", lambda repo: Jobs())
    r = bob.post("/coach/ask", json={"question": "How do I entry on Ancient?"})
    assert r.status_code == 200 and "event: answer" in r.text and '"messageId": null' in r.text
    assert seen == [None]
    assert new_client().post("/coach/ask", json={"question": "How do I entry?"}).status_code == 401


def test_cited_findings_carry_map_and_round(people, monkeypatch):
    mid, pid, _admin, alice, *_ = people
    finding = repo.analysis.findings(mid, pid)[0]
    token = f"M1:{finding.id}"

    class Jobs:
        async def ask_across(self, *args, **kwargs):
            return AskOutcome(f"You die early here [{token}].", [token], "agent")

    monkeypatch.setattr("app.api.routes.pipeline_module.coach_jobs", lambda repo: Jobs())
    text = alice.post(f"/players/{pid}/ask", json={"question": "Where do I die?"}).text
    assert f'"citedFindings": {{"{token}": {{"map": ' in text and f'"round": {finding.round}' in text
    [row] = alice.get(f"/players/{pid}/ask-history").json()
    assert row["matches"] == {"M1": mid}
    cited = row["citedFindings"][token]
    assert cited["round"] == finding.round
    assert cited["map"] == (repo.get(mid) or {}).get("match", {}).get("map")
    assert "when" in cited
