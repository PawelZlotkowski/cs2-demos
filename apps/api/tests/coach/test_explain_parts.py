"""explain_moment.v7: the three-part explanation ("What happened:", "Why it matters:", "Next time:")
passes the verifier through the explain job, in English and Polish; a v6 single paragraph still does."""

from __future__ import annotations

import asyncio

import pytest

from app.coach.agent import TraceWriter
from app.coach.backends import InProcessTools
from app.coach.jobs import CoachJobs
from app.coach.llm_client import MockLLMClient
from app.repositories.matches import repo

MARKERS = ("What happened:", "Why it matters:", "Next time:")


def texts(i: dict[str, str]) -> dict[str, str]:
    swm, dp = i["shot_while_moving"], i["dry_peek"]
    return {
        "en": (
            f"What happened: You fired 2 of 2 shots with the ak47 while moving at 206 u/s in Mid [{swm}].\n\n"
            f"Why it matters: You died 0.16 s after first contact with no flash from the team [{dp}].\n\n"
            f"Next time: Wait for a teammate's flash before you peek Mid [{dp}]."
        ),
        "pl": (
            f"What happened: Oddałeś 2 z 2 strzałów z ak47, poruszając się z prędkością 206 u/s na Mid [{swm}].\n\n"
            f"Why it matters: Zginąłeś 0,16 s po pierwszym kontakcie, bez flasha od drużyny [{dp}].\n\n"
            f"Next time: Poczekaj na flasha od kolegi, zanim wyjrzysz na Mid [{dp}]."
        ),
        # A v6 explanation: one paragraph, no markers
        "old": (
            f"You fired 2 of 2 shots with the ak47 while moving at 206 u/s in Mid [{swm}]. "
            f"You died 0.16 s after first contact with no flash from the team, so wait for support next time [{dp}]."
        ),
    }


@pytest.mark.parametrize("kind,lang", [("en", "en"), ("pl", "pl"), ("old", "en")])
def test_three_part_and_single_paragraph_explanations_pass(analysed, tmp_path, kind, lang):
    mid, pid = analysed
    i = {f.detector: f.id for f in repo.analysis.findings(mid, pid)}
    jobs = CoachJobs(repo, llm=MockLLMClient([texts(i)[kind]]), tools_factory=InProcessTools,
                     traces=TraceWriter(tmp_path / "traces"))
    expl = asyncio.run(jobs.explain(mid, pid, "m1", lang))
    assert expl.source == "agent" and expl.verifier_errors == [], expl.verifier_errors
    assert expl.prompt_version == "explain_moment.v7"
    if kind != "old":
        # autocite rejoins sentences with a space, so the blank lines go; the markers stay in order
        at = [expl.text.index(m) for m in MARKERS]
        assert at == sorted(at) and at[0] == 0
