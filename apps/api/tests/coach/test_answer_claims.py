"""Coach page answers: no bare match refs (M7) in the prose, and "every match" cites each match.

Seen live on 1 Dec: "You died with unused utility in every analysed match: M1, M2, M3, M5, M6, M7,
and M8" for a player with 8 matches passed the verifier."""

from __future__ import annotations

import asyncio

from app.coach import tools
from app.coach.agent import TraceWriter
from app.coach.backends import InProcessTools
from app.coach.jobs import CoachJobs, drop_bare_match_refs
from app.coach.llm_client import MockLLMClient
from app.coach.verify import VerifyContext, verify_text
from app.models.contracts import CoachAskRequest, Finding
from app.repositories.matches import repo

REFS = [f"M{n}" for n in range(1, 9)]
# Round 17 on Ancient for M2, round 22 for M7 and M8, as in the 1 Dec answer
ROUNDS = {"M2": 17, "M7": 22, "M8": 22}


def finding(fid: str, rnd: int) -> Finding:
    return Finding.model_validate({
        "id": fid, "detector": "unused_utility", "kind": "mistake", "round": rnd, "t": 40.0, "tick": 1,
        "playerId": "p", "zone": "B site", "severity": 0.6, "evidence": {}, "summary": "s", "template": "unused_utility",
    })


def coach_ctx() -> VerifyContext:
    ctx = VerifyContext.build([finding(f"{r}:F{n}", ROUNDS.get(r, 5)) for n, r in enumerate(REFS, start=1)])
    ctx.match_refs = set(REFS)
    return ctx


def check(text: str, ctx: VerifyContext | None = None, lang: str = "en"):
    # As in CoachJobs._answer for ask_across: the clean-up, then the check
    return verify_text(drop_bare_match_refs(text), ctx or coach_ctx(), lang, require_citation=False, max_sentences=4)


TAIL = ("Examples of this include dying in the B site on Ancient during round 17 [M2:F2] and dying in the "
        "B site on Anubis during round 22 of both M7 [M7:F7] and M8 [M8:F8].")


def test_the_1_dec_answer_fails_on_its_bare_refs_and_every_match():
    out = check("You died with unused utility in every analysed match: M1, M2, M3, M5, M6, M7, and M8. " + TAIL)
    assert not out.ok
    assert any("M1, M2, M3, M5, M6, M7, M8 outside a citation" in e for e in out.errors), out.errors
    assert any('says "every analysed match" but cites findings from 3 of the player\'s 8 matches' in e for e in out.errors)


def test_every_match_needs_a_citation_from_each_match():
    seven = "[M1:F1, M2:F2, M3:F3, M5:F5, M6:F6, M7:F7, M8:F8]"
    out = check(f"You died with unused utility in every analysed match {seven}. " + TAIL)
    assert out.errors == [
        'The text says "every analysed match" but cites findings from 7 of the player\'s 8 matches. '
        "Cite a finding from each match, or do not claim every match."
    ]
    all_eight = seven.replace("M3:F3,", "M3:F3, M4:F4,")
    assert check(f"You died with unused utility in every analysed match {all_eight}. " + TAIL).ok
    for claim in ("in each match", "in all of your matches", "in all 8 matches"):
        errors = check(f"You died with unused utility {claim} [M1:F1].").errors
        assert any("cites findings from 1 of the player's 8 matches" in e for e in errors), (claim, errors)
    # One map is not every match; neither is a count of some matches
    assert check("You died with unused utility in every match on Anubis [M7:F7, M8:F8].").ok
    assert check("You died with unused utility in two matches [M7:F7, M8:F8].").ok


def test_a_ref_right_before_its_own_citation_is_dropped():
    text = "You died with unused utility in round 22 of both M7 [M7:F7] and match M8 [M8:F8]."
    assert drop_bare_match_refs(text) == "You died with unused utility in round 22 of both [M7:F7] and [M8:F8]."
    assert check(text).ok
    # Only before its own match's citation
    assert drop_bare_match_refs("In M4 [M2:F2] you died.") == "In M4 [M2:F2] you died."


def test_any_other_bare_ref_is_an_error_but_guns_are_not():
    out = check("In match M4 you died with a smoke left in round 17 [M2:F2].")
    assert out.errors == [
        "The text names M4 outside a citation, and the player does not see match numbers. "
        "Cite the finding instead, e.g. [M4:F3], or leave the match number out."
    ]
    assert check("You died with a smoke left and the M4A1 in hand [M2:F2], and once with the M249 [M7:F7].").ok


def test_studio_answers_are_unaffected():
    studio = VerifyContext.build([finding("F1", 5), finding("F2", 9)])
    assert verify_text("You died with unused utility in every match like this one, M4 or not [F1].", studio, "en").ok


def test_polish_every_match_claim():
    claim = "Zginąłeś z niewykorzystanymi granatami w każdym meczu"
    out = check(f"{claim} [M1:F1, M2:F2].", lang="pl")
    assert any('"każdym meczu"' in e and "2 of the player's 8" in e for e in out.errors), out.errors
    every = ", ".join(f"{r}:F{n}" for n, r in enumerate(REFS, start=1))
    assert check(f"{claim} [{every}].", lang="pl").ok
    assert check(f"{claim} na Anubisie [M7:F7, M8:F8].", lang="pl").ok


def test_coach_page_shows_the_cleaned_answer_and_repairs_a_bare_ref(analysed, tmp_path):
    _mid, pid = analysed
    f = tools.cross_match_findings(pid)[0][2]
    bad = f"In match M1 you made this mistake in round {f.round} [{f.id}]."
    good = f"You made this mistake in every analysed match, as in round {f.round} of M1 [{f.id}]."
    llm = MockLLMClient([bad, good])
    jobs = CoachJobs(repo, llm=llm, tools_factory=InProcessTools, traces=TraceWriter(tmp_path / "traces"))
    out = asyncio.run(jobs.ask_across(pid, CoachAskRequest(question="Where do I repeat mistakes?", language="en")))
    assert out.source == "agent", out.errors
    assert out.answer == f"You made this mistake in every analysed match, as in round {f.round} [{f.id}]."
    repair = llm.requests[1]["messages"][-1]["content"]
    assert "M1 outside a citation" in repair
