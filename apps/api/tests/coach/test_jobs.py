"""T25–T27: selection, explanation and Ask jobs with a scripted model (no GPU)."""

from __future__ import annotations

import asyncio
import json

import pytest

from app.coach.agent import TraceWriter
from app.coach.backends import InProcessTools, MCPTools
from app.coach.jobs import CoachJobs, parse_json_object
from app.coach.llm_client import ChatResult, LLMError, MockLLMClient, call
from app.coach.mcp_server import build_server
from app.core.config import settings
from app.models.contracts import AskRequest, MatchStatus
from app.processing import pipeline as pipe_mod
from app.repositories.matches import repo


def ids(mid, pid) -> dict[str, str]:
    # Context can support a moment and an explanation, but cannot lead a pick.
    return {f.detector: f.id for f in repo.analysis.findings(mid, pid)}


def picks_json(mid, pid) -> str:
    i = ids(mid, pid)
    return json.dumps(
        {
            "moments": [
                {"round": 1, "t0": 10.5, "t1": 18.6, "findingIds": [i["dry_peek"], i["shot_while_moving"]],
                 "kind": "mistake", "pickedBecause": f"[{i['dry_peek']}] Peeked Mid without a flash."},
                {"round": 2, "t0": 10.6, "t1": 18.6, "findingIds": [i["good_plays"]], "kind": "good",
                 "pickedBecause": f"[{i['good_plays']}] Opened the round in Mid."},
            ]
        }
    )


def good_text(mid, pid) -> str:
    i = ids(mid, pid)
    return (
        f"You fired 2 of 2 shots with the ak47 while moving at 206 u/s in Mid [{i['shot_while_moving']}]. "
        f"You died 0.16 s after first contact with no flash from the team, so wait for support next time [{i['dry_peek']}]."
    )


def jobs_with(responses, tmp_path, tools="inprocess") -> tuple[CoachJobs, MockLLMClient]:
    llm = MockLLMClient(responses)
    factory = InProcessTools if tools == "inprocess" else (lambda: MCPTools(build_server()))
    return CoachJobs(repo, llm=llm, tools_factory=factory, traces=TraceWriter(tmp_path / "traces")), llm


def traces(tmp_path) -> list[dict]:
    return [json.loads(line) for p in (tmp_path / "traces").glob("*.jsonl") for line in p.read_text().splitlines()]


def test_local_clip_note_reaches_contextual_ask_and_explanation(analysed, tmp_path, monkeypatch):
    import hashlib
    import httpx

    mid, pid = analysed
    jobs, llm = jobs_with([good_text(mid, pid)] * 2, tmp_path)
    monkeypatch.setattr(jobs, "_map", lambda match_id: "Ancient")
    monkeypatch.setattr(settings, "work_dir", tmp_path)
    monkeypatch.setattr(settings, "labeler_url", "http://127.0.0.1:8765")
    monkeypatch.setattr(settings, "auth_enabled", False)
    (tmp_path / f"{mid}.dem").write_bytes(b"different reviewed demo")
    note = "Look for cover before suggesting a change."
    lookups = []

    def lookup(request):
        assert request.url.path == "/api/coach-examples"
        data = json.loads(request.content)
        assert data["map"] == "de_ancient" and data["language"] == "en"
        assert data["demoHash"] == hashlib.sha256(b"different reviewed demo").hexdigest()
        lookups.append(data)
        return httpx.Response(200, json=[{"revision":19, "detector":"shot_while_moving",
            "language":"en","signal":None,"decision":None,"note":note}])

    client = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client(transport=httpx.MockTransport(lookup), **kw))
    result = asyncio.run(jobs.ask(mid, pid, AskRequest(question="How was that round?", round=1, language="en")))
    explanation = asyncio.run(jobs.explain(mid, pid, "r1", "en", store=False))
    assert result.source == explanation.source == "agent"
    assert len(lookups) == 2 and all("shot_while_moving" in q["detectors"] for q in lookups)
    assert all(note in r["messages"][1]["content"] for r in llm.requests)
    assert all(t["clipExampleRevisions"] == [19] for t in traces(tmp_path))


def test_exported_notes_reach_ask_without_a_labeller(analysed, tmp_path, monkeypatch):
    import hashlib

    from app.coach import examples

    mid, pid = analysed
    jobs, llm = jobs_with([good_text(mid, pid)], tmp_path)
    monkeypatch.setattr(jobs, "_map", lambda match_id: "Anubis")
    monkeypatch.setattr(settings, "work_dir", tmp_path)
    monkeypatch.setattr(settings, "labeler_url", None)
    monkeypatch.setattr(settings, "auth_enabled", False)
    monkeypatch.setattr(examples, "_note_folders", lambda: {tmp_path})
    (tmp_path / f"{mid}.dem").write_bytes(b"current demo")
    current = "demo-" + hashlib.sha256(b"current demo").hexdigest()

    def demo(split, permitted):
        return {"metadata": {"id": "x", "map": "de_ancient", "players": [{"name": "zock9"}]},
                "provenance": {"split": split, "trainingPermitted": permitted, "sourceMatchId": ""}}

    def entry(match, finding, revision, saved, note, status="complete"):
        return {"kind": "clip", "revision": revision, "savedAt": saved, "label": {
            "status": status, "notes": note, "language": "en", "matchId": match, "playerId": "1",
            "snapshotId": "s", "labeller": "Aleksander", "verdict": "correct", "assessment": "mistake",
            "finding": {"id": finding, "detector": "shot_while_moving", "evidence": {}},
            "footage": {"alignmentConfirmed": True}}}

    export = {"format": "round-reviewer-notes-v1", "labeller": "Aleksander",
              "demos": {"demo-train": demo("train", True), "demo-held": demo("unassigned", False), current: demo("train", True)},
              "labels": [entry("demo-train", "F1", 3, "1", "zock9 should have waited for the flash"),
                         entry("demo-train", "F2", 5, "1", "old note"),
                         entry("demo-train", "F2", 9, "2", "old note", status="draft"),  # withdrawn
                         entry("demo-held", "F1", 20, "1", "held-out note"),
                         entry(current, "F1", 30, "1", "own demo note")]}
    (tmp_path / "Aleksander-notes.json").write_text(json.dumps(export))

    out = asyncio.run(jobs.ask(mid, pid, AskRequest(question="What should I have done?", round=1, language="en")))
    prompt = llm.requests[0]["messages"][1]["content"]
    assert out.source == "agent"
    assert "player should have waited for the flash" in prompt and "zock9" not in prompt
    assert not any(n in prompt for n in ("old note", "held-out note", "own demo note"))
    assert traces(tmp_path)[0]["clipExamplesFrom"] == "files" and traces(tmp_path)[0]["clipExampleRevisions"] == [3]


def test_ask_about_a_round_gets_the_round_data(analysed, tmp_path):
    """Live models answered without calling a tool, so the coach gets the round looked up already."""
    mid, pid = analysed
    jobs, llm = jobs_with([good_text(mid, pid)], tmp_path)
    asyncio.run(jobs.ask(mid, pid, AskRequest(question="What should I have done?", round=1, language="en")))
    prompt = llm.requests[0]["messages"][1]["content"]
    assert all(f"{label}: {{" in prompt for label in ("Round timeline", "Your numbers this round", "Everyone just before the moment"))
    assert '"buy":' in prompt and "get_round_timeline" not in prompt


# --- selection ---


@pytest.mark.parametrize("tools", ["inprocess", "mcp"])
def test_selection_stores_agent_moments(analysed, tmp_path, tools):
    mid, pid = analysed
    jobs, llm = jobs_with([f"<think>weighing</think>{picks_json(mid, pid)}"], tmp_path, tools)
    out = asyncio.run(jobs.select_moments(mid, pid))
    assert out.source == "agent" and not out.errors
    assert [m.source for m in repo.analysis.moments(mid, pid)] == ["agent", "agent"]
    req = llm.requests[0]
    assert req["thinking"] is True and req["response_format"]["type"] == "json_schema"
    assert "id | kind | detector" in req["messages"][1]["content"]
    t = traces(tmp_path)[0]
    assert t["job"] == "select_moments" and t["source"] == "agent" and t["promptVersion"] == "select_moments.v4"
    assert t["attempts"][0]["reasoningChars"] == len("weighing")


def test_selection_repairs_once(analysed, tmp_path):
    mid, pid = analysed
    wrong = json.loads(picks_json(mid, pid))
    wrong["moments"][0]["findingIds"] = ["F99"]
    jobs, llm = jobs_with([json.dumps(wrong), picks_json(mid, pid)], tmp_path)
    out = asyncio.run(jobs.select_moments(mid, pid))
    assert out.source == "agent"
    repair = llm.requests[1]["messages"][-1]["content"]
    assert "failed these checks" in repair and "F99" in repair


def test_selection_falls_back_to_the_ranker(analysed, tmp_path):
    mid, pid = analysed
    before = repo.analysis.moments(mid, pid)
    jobs, _ = jobs_with(["not json", "still not json"], tmp_path)
    out = asyncio.run(jobs.select_moments(mid, pid))
    assert out.source == "ranker" and out.errors
    assert repo.analysis.moments(mid, pid) == before
    assert traces(tmp_path)[0]["source"] == "ranker"


def test_selection_survives_a_dead_server(analysed, tmp_path):
    mid, pid = analysed

    class Down(MockLLMClient):
        def chat(self, messages, **kw):
            raise LLMError("Model server unreachable")

    jobs = CoachJobs(repo, llm=Down([]), tools_factory=InProcessTools, traces=TraceWriter(tmp_path / "traces"))
    out = asyncio.run(jobs.select_moments(mid, pid))
    assert out.source == "ranker" and "unreachable" in out.errors[0]


def test_parse_json_object():
    assert parse_json_object('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_json_object('Sure: {"a": {"b": 2}} done') == {"a": {"b": 2}}
    assert parse_json_object("no") is None


# --- explanations ---


def test_explain_moment_with_tools(analysed, tmp_path):
    mid, pid = analysed
    i = ids(mid, pid)
    jobs, llm = jobs_with(
        [ChatResult(content="", tool_calls=[call("get_finding", {"finding_id": i["dry_peek"]})]), good_text(mid, pid)],
        tmp_path,
    )
    expl = asyncio.run(jobs.explain(mid, pid, "m1", "en"))
    assert expl.source == "agent" and expl.verifier_errors == []
    assert i["dry_peek"] in expl.finding_ids and expl.prompt_version == "explain_moment.v7"
    assert repo.analysis.explanation(mid, pid, "m1", "en") == expl
    assert llm.requests[0]["thinking"] is False
    t = traces(tmp_path)[0]
    assert t["verifier"]["ok"] and t["runs"][0]["steps"][0]["tool"] == "get_finding"


def test_explain_repairs_then_falls_back_to_templates(analysed, tmp_path):
    mid, pid = analysed
    bad = "You died 40 m from your team in Mid."
    jobs, llm = jobs_with([bad, bad], tmp_path)
    expl = asyncio.run(jobs.explain(mid, pid, "m1", "pl"))
    assert expl.source == "template"
    assert any("40" in e for e in expl.verifier_errors)
    assert "Śmierć" in expl.text or "strzałów" in expl.text  # Polish templates
    assert "failed these checks" in llm.requests[1]["messages"][-1]["content"]
    assert traces(tmp_path)[0]["repaired"] is True


def test_explain_round_on_demand(analysed, tmp_path):
    mid, pid = analysed
    jobs, _ = jobs_with([good_text(mid, pid)], tmp_path)
    expl = asyncio.run(jobs.explain(mid, pid, "r1", "en"))
    assert expl.target == "r1" and expl.source == "agent"


def test_explain_without_model_uses_templates(analysed, tmp_path):
    mid, pid = analysed
    jobs = CoachJobs(repo, traces=TraceWriter(tmp_path / "traces"))  # real client, RR_LLM_ENABLED off
    expl = asyncio.run(jobs.explain(mid, pid, "m2", "nl"))
    assert expl.source == "template" and expl.citations


# --- Ask ---


def test_ask_reports_steps_and_verifies(analysed, tmp_path):
    mid, pid = analysed
    i = ids(mid, pid)
    answer = f"You opened round 2 by killing P6 in Mid with the ak47 [{i['good_plays']}]."
    jobs, _ = jobs_with([ChatResult(content="", tool_calls=[call("list_findings", {"round": 2})]), answer], tmp_path)
    steps: list[dict] = []
    out = asyncio.run(
        jobs.ask(mid, pid, AskRequest(question="What went well in round 2?", round=2, language="en"), on_step=steps.append)
    )
    assert out.source == "agent" and out.answer == answer
    assert [s["tool"] for s in steps] == ["list_findings"]


def test_ask_about_a_round_only_sees_that_round(analysed, tmp_path):
    """A Studio question gets round tools only, with the round bound: the model cannot ask about round 3."""
    mid, pid = analysed
    i = ids(mid, pid)
    answer = f"You opened round 2 by killing P6 in Mid with the ak47 [{i['good_plays']}]."
    jobs, llm = jobs_with([ChatResult(content="", tool_calls=[call("list_findings", {"round": 3})]), answer], tmp_path)
    out = asyncio.run(jobs.ask(mid, pid, AskRequest(question="What went well?", round=2, language="en")))
    assert out.source == "agent"
    offered = {t["function"]["name"]: t["function"]["parameters"] for t in llm.requests[0]["tools"]}
    assert "get_player_history" not in offered and "get_match_totals" not in offered
    assert "round" not in offered["list_findings"].get("properties", {})
    listed = json.loads(next(m["content"] for m in llm.requests[1]["messages"] if m.get("role") == "tool"))
    assert listed["findings"] and {f["round"] for f in listed["findings"]} == {2}


def test_ask_falls_back_with_findings_in_view(analysed, tmp_path):
    mid, pid = analysed
    jobs, _ = jobs_with(["Made up 99 kills.", "Still 99."], tmp_path)
    out = asyncio.run(jobs.ask(mid, pid, AskRequest(question="Why?", momentId="m1", language="en")))
    assert out.source == "template" and out.citations


# --- pipeline with the coach on ---


def test_pipeline_runs_selecting_and_explaining(analysed, tmp_path, monkeypatch):
    mid, pid = analysed
    monkeypatch.setattr(settings, "llm_enabled", True)
    seen_status: list[str] = []
    real_set = repo.set_status

    def spy(match_id, status, **kw):
        seen_status.append(getattr(status, "value", status))
        return real_set(match_id, status, **kw)

    monkeypatch.setattr(repo, "set_status", spy)
    # Selection, two moment explanations, then the review summary and wrap-up
    jobs, _ = jobs_with([picks_json(mid, pid), *[good_text(mid, pid)] * 4], tmp_path)
    monkeypatch.setattr(pipe_mod, "coach_jobs", lambda _repo: jobs)

    pipe_mod.pipeline.select_player(mid, pid, language="en", run_async=False)
    assert seen_status == ["detecting", "selecting", "explaining", "complete"]
    assert [m.source for m in repo.analysis.moments(mid, pid)] == ["agent", "agent"]
    assert repo.analysis.explanation(mid, pid, "m1", "en").source == "agent"
    assert repo.analysis.explanation(mid, pid, "summary", "en").source == "agent"
    assert repo.analysis.explanation(mid, pid, "wrapup", "en").source == "agent"
    stages = {s.id: s for s in pipe_mod.pipeline.status_response(mid).stages}
    assert stages[MatchStatus.selecting].detail == "2 moments picked by the coach"
    assert stages[MatchStatus.explaining].state == "done"


def test_pipeline_without_model_hides_coach_stages(analysed):
    mid, _ = analysed
    ids_ = [s.id for s in pipe_mod.pipeline.status_response(mid).stages]
    assert MatchStatus.selecting not in ids_ and ids_[-1] == MatchStatus.detecting


def test_explanation_can_cite_knowledge_it_looked_up(analysed, tmp_path):
    mid, pid = analysed
    from app.rag.index import default_index

    passage = default_index().search("moving while shooting", k=1)[0]
    i = ids(mid, pid)
    text = (
        f"You fired 2 of 2 shots while moving at 206 u/s in Mid [{i['shot_while_moving']}]. "
        f"Stop before you shoot, because running shots spread widely [{passage.id}]."
    )
    jobs, _ = jobs_with(
        [ChatResult(content="", tool_calls=[call("search_knowledge", {"query": "moving while shooting", "k": 1})]), text],
        tmp_path,
    )
    expl = asyncio.run(jobs.explain(mid, pid, "m1", "en"))
    assert expl.source == "agent", expl.verifier_errors
    assert passage.id in expl.citations


def test_citing_knowledge_that_was_not_looked_up_fails(analysed, tmp_path):
    mid, pid = analysed
    i = ids(mid, pid)
    text = f"You fired while moving in Mid [{i['shot_while_moving']}]. Stop first [K3]."
    jobs, _ = jobs_with([text, text], tmp_path)
    expl = asyncio.run(jobs.explain(mid, pid, "m1", "en"))
    assert expl.source == "template" and any("K3" in e for e in expl.verifier_errors)


# --- how-to questions answered from knowledge cards ---


def _cards(question, map_name=None, k=5):
    from app.rag.index import default_index

    return default_index().search(question, map_name=map_name, k=k)


def test_how_to_question_gets_cards_and_a_cited_answer_passes(analysed, tmp_path):
    from app.coach.jobs import knowledge_in
    from app.models.contracts import CoachAskRequest

    _mid, pid = analysed
    q = "How do I entry on Ancient?"
    first, second = _cards(q)[:2]
    assert first.map in ("de_ancient", "all")
    # A short numbered sequence: step numbers are not facts and do not count as sentences
    answer = f"1. Go in with a teammate right behind you [{first.id}].\n2. Use the utility your team throws for you [{second.id}]."
    jobs, llm = jobs_with([answer], tmp_path)
    out = asyncio.run(jobs.ask_across(pid, CoachAskRequest(question=q, language="en")))
    assert out.source == "agent", out.errors
    assert {first.id, second.id} <= set(out.citations)
    prompt = llm.requests[0]["messages"][1]["content"]
    assert "Knowledge cards for the question" in prompt and f'{{"id":"{first.id}","map":"{first.map}"' in prompt
    assert "Sources:" not in prompt and "Keywords:" not in prompt
    run_messages = traces(tmp_path)[0]["runs"][0]["messages"]
    assert first.id in knowledge_in(run_messages)  # traced like a search_knowledge result
    assert "search_knowledge" in {t["function"]["name"] for t in llm.requests[0]["tools"]}


def test_uncited_advice_fails_and_no_notes_passes(analysed, tmp_path):
    from app.coach.verify import NO_KNOWLEDGE_CITATION
    from app.models.contracts import CoachAskRequest

    _mid, pid = analysed
    req = CoachAskRequest(question="How do I hold A site on Anubis?", language="en")
    advice = "Hold the site from a safe angle and wait for your teammates before you peek."
    jobs, llm = jobs_with([advice, advice], tmp_path)
    out = asyncio.run(jobs.ask_across(pid, req))
    assert out.source == "template" and NO_KNOWLEDGE_CITATION in out.errors
    assert "no notes on that" in llm.requests[1]["messages"][-1]["content"]

    jobs, _ = jobs_with(["The coach has no notes on that yet."], tmp_path)
    out = asyncio.run(jobs.ask_across(pid, req))
    assert out.source == "agent" and out.answer == "The coach has no notes on that yet."


def test_polish_question_retrieves_map_cards(analysed, tmp_path):
    from app.models.contracts import CoachAskRequest

    _mid, pid = analysed
    jobs, llm = jobs_with(["Trener nie ma notatek na ten temat."], tmp_path)
    out = asyncio.run(jobs.ask_across(pid, CoachAskRequest(question="jak bronić B na Anubisie?", language="pl")))
    assert out.source == "agent", out.errors
    cards = [json.loads(line) for line in llm.requests[0]["messages"][1]["content"].splitlines() if line.startswith('{"id":"K')]
    assert cards and any(c["map"] == "de_anubis" for c in cards)
    assert all(c["map"] in ("de_anubis", "all") for c in cards)


def test_studio_ask_gets_cards_for_the_round_side(analysed, tmp_path):
    mid, pid = analysed
    jobs, llm = jobs_with([good_text(mid, pid)], tmp_path)
    out = asyncio.run(jobs.ask(mid, pid, AskRequest(question="What should I have done?", round=1, language="en")))
    assert out.source == "agent", out.errors
    prompt = llm.requests[0]["messages"][1]["content"]
    assert prompt.index("Knowledge cards for the question") < prompt.index("Question: What should I have done?")


def test_polish_kill_words_reach_only_polish_prompts():
    # 22 Nov: with the rule in every language, Gemma wrote "eliminacje" in English answers
    from app.coach.jobs import LANGUAGE_NOTES
    from app.coach.prompts import load_prompt

    for name in ("explain_moment", "answer_question", "answer_across"):
        prompt = load_prompt(name)
        assert "eliminacje" not in prompt.render(language="English", language_notes=LANGUAGE_NOTES["en"])
        assert "eliminacje" in prompt.render(language="Polish", language_notes=LANGUAGE_NOTES["pl"])


def test_is_howto_separates_general_questions_from_questions_about_the_round():
    from app.coach.jobs import is_howto

    howto = [
        "How do I hold B site on Anubis?", "how do I entry A on anubis", "Jak bronić A na Ancient?",
        "jak wejsc na B na ancient", "ile kasy po przegranej pistoletowce", "Kiedy powinienem rotować?",
        "co rzucic zeby wejsc na B", "what does the entry fragger do",
    ]
    about_round = [
        "Why did I die in this round?", "What should I have done differently here?", "Co zrobiłem źle w tej rundzie?",
        "How could I have won this round?", "Jak powinienem to rozegrać?", "Czemu zginąłem?", "Explain F3",
    ]
    assert [q for q in howto if not is_howto(q)] == []
    assert [q for q in about_round if is_howto(q)] == []
