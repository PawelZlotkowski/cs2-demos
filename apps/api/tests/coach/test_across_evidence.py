"""Coach page Ask: the player's matches, history and most relevant findings are put in the message
before the model runs, so an answer needs no tool call (live Gemma often made none)."""

from __future__ import annotations

import asyncio

from app.coach import tools
from app.coach.agent import TraceWriter
from app.coach.backends import InProcessTools
from app.coach.jobs import ACROSS_K, CoachJobs, _match_evidence, select_across
from app.coach.llm_client import MockLLMClient
from app.models.contracts import CoachAskRequest, Finding
from app.repositories.matches import repo


def _jobs(responses, tmp_path) -> tuple[CoachJobs, MockLLMClient]:
    llm = MockLLMClient(responses)
    return CoachJobs(repo, llm=llm, tools_factory=InProcessTools, traces=TraceWriter(tmp_path / "traces")), llm


def fx(ref, n, template, kind, severity, map_name="de_ancient", evidence=None):
    f = Finding.model_validate({
        "id": f"{ref}:F{n}", "detector": template.split(".")[0], "kind": kind, "round": n, "t": 12.3, "tick": 1,
        "playerId": "p", "zone": "Mid", "severity": severity, "evidence": evidence or {}, "summary": "s",
        "template": template,
    })
    return ref, {"match": {"map": map_name}}, f


ACROSS = [
    fx("M2", 1, "untraded_death", "mistake", 0.9),
    fx("M2", 2, "good_plays.multi_kill", "good", 0.8),
    fx("M2", 3, "team_flash", "mistake", 0.3),
    fx("M1", 4, "team_flash", "mistake", 0.5, "de_anubis"),
    fx("M1", 5, "dry_peek", "mistake", 0.7, "de_anubis"),
    fx("M1", 6, "good_plays.flash_assist", "good", 0.6, "de_anubis"),
]


def picked_ids(question, across=ACROSS):
    return [f.id for _r, _rec, f in select_across(question, across)[0]]


def test_flash_question_picks_team_flash_findings_first_in_english_and_polish():
    for q in ("Where did I flash my own team?", "Gdzie oślepiłem swoją drużynę?", "kiedy rzucam flesza w swoich"):
        assert picked_ids(q) == ["M1:F4", "M2:F3"], q


def test_named_map_narrows_to_that_map():
    assert picked_ids("What do I do wrong on Anubis?") == ["M1:F5", "M1:F4"]
    assert select_across("What do I do wrong on Anubis?", ACROSS)[1] == 2


def test_question_matching_nothing_falls_back_to_mistakes_and_good_plays():
    many = [fx("M3", n, "untraded_death", "mistake", 0.95) for n in range(20)] + ACROSS
    for q in ("Any thoughts?", "Where do I clutch on Anubis?"):
        picked, total = select_across(q, many)
        assert len(picked) == ACROSS_K and total == len(many)
        assert {f.kind for _r, _rec, f in picked} == {"mistake", "good"}
        assert picked[0][2].severity == 0.95


def test_ties_prefer_the_newer_match():
    tied = [fx("M1", 1, "dry_peek", "mistake", 0.5), fx("M3", 2, "dry_peek", "mistake", 0.5),
            fx("M2", 3, "dry_peek", "mistake", 0.5)]
    assert picked_ids("Do I peek without a flash?", tied) == ["M3:F2", "M2:F3", "M1:F1"]


def test_message_carries_matches_history_and_findings_only_with_a_player(analysed, tmp_path):
    _mid, pid = analysed
    jobs, llm = _jobs(["The coach has no notes on that yet."] * 2, tmp_path)
    asyncio.run(jobs.ask_across(pid, CoachAskRequest(question="What mistake do I repeat most?", language="en")))
    prompt = llm.requests[0]["messages"][1]["content"]
    first = select_across("What mistake do I repeat most?", tools.cross_match_findings(pid))[0][0][2]
    assert '{"playerMatches":[{"ref":"M1"' in prompt and '"per10Rounds"' in prompt
    assert f'{{"id":"{first.id}"' in prompt and "find_moments tool can fetch the others" in prompt
    assert "get_player_history" not in prompt  # a tool name here was copied as a citation

    jobs, llm = _jobs(["The coach has no notes on that yet."], tmp_path)
    asyncio.run(jobs.ask_across(None, CoachAskRequest(question="What mistake do I repeat most?", language="en")))
    prompt = llm.requests[0]["messages"][1]["content"]
    assert "playerMatches" not in prompt and "per10Rounds" not in prompt and '"id":"M1:F' not in prompt


def test_one_step_answer_from_preloaded_evidence_passes(analysed, tmp_path):
    _mid, pid = analysed
    q = "What mistake do I repeat most?"
    f = select_across(q, tools.cross_match_findings(pid))[0][0][2]
    history = tools.TOOLS["get_player_history"](player_id=pid)
    matches = tools.TOOLS["list_matches"](player_id=pid)["playerMatches"]
    answer = (f"You played {history['rounds']} rounds and made {matches[0]['mistakes']} mistakes in that match. "
              f"One example is round {f.round} [{f.id}].")
    jobs, llm = _jobs([answer], tmp_path)
    out = asyncio.run(jobs.ask_across(pid, CoachAskRequest(question=q, language="en")))
    assert out.source == "agent", out.errors
    assert f.id in out.citations and len(llm.requests) == 1


def test_block_for_seven_matches_and_ninety_findings_fits_the_budget(analysed, monkeypatch):
    _mid, pid = analysed
    real = [f for _r, _rec, f in tools.cross_match_findings(pid)]
    across = [
        (f"M{m}", {"match": {"map": "de_ancient" if m % 2 else "de_anubis"}},
         real[(m * 13 + i) % len(real)].model_copy(update={"id": f"M{m}:F{i + 1}"}))
        for m in range(7, 0, -1) for i in range(13)
    ]
    rows = [{"ref": f"M{m}", "map": "de_anubis", "when": "2026-11-28T21:14:00Z", "score": "13-11",
             "rounds": 24, "mistakes": 9, "goodPlays": 5} for m in range(1, 8)]
    detectors = {d: {"count": 12, "per10Rounds": 0.7, "perMatch": [1, 2, 0, 3, 2, 1, 3]} for d in
                 ("untraded_death", "shot_while_moving", "unused_utility", "dry_peek", "team_flash",
                  "opening_duel", "economy_mismatch", "late_rotation", "repeated_death_zone", "good_plays")}
    monkeypatch.setitem(tools.TOOLS, "list_matches", lambda **_: {"playerMatches": rows})
    monkeypatch.setitem(tools.TOOLS, "get_player_history",
                        lambda **_: {"matches": 7, "rounds": 168, "detectors": detectors})
    block = "\n".join(_match_evidence(pid, "What mistake do I repeat most?", across, set()))
    # About 3 characters a token for this JSON: under about 2,500 tokens
    assert len(block) < 7500, len(block)


def test_bare_match_refs_are_dropped_outside_the_citations():
    from app.coach.jobs import drop_bare_match_refs

    text = (
        "You traded well in round 17 of your Anubis match (M2), where you killed X [M2:F15]. "
        "In Ancient on M6, you died in Ruins [M6:F8, M2:F7], and in round 15 of M7 you got 3 kills with the M4A1 [M7:F4]."
    )
    assert drop_bare_match_refs(text) == (
        "You traded well in round 17 of your Anubis match, where you killed X [M2:F15]. "
        "In Ancient, you died in Ruins [M6:F8, M2:F7], and in round 15 you got 3 kills with the M4A1 [M7:F4]."
    )
    assert drop_bare_match_refs("Nothing to change here [K12345].") == "Nothing to change here [K12345]."


def test_match_words_and_source_names_in_brackets_are_dropped_too():
    from app.coach.jobs import drop_bare_match_refs

    assert drop_bare_match_refs("In Ancient on round 5 of match M6 you died in Ruins [M6:F8].") == (
        "In Ancient on round 5 you died in Ruins [M6:F8]."
    )
    assert drop_bare_match_refs("Zdarza się to 2.1 razy na 10 rund [history]. W meczu M2 zginąłeś [M2:F7].") == (
        "Zdarza się to 2.1 razy na 10 rund. W meczu zginąłeś [M2:F7]."
    )
