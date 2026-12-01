"""A round named next to a citation must be the cited finding's round."""

from __future__ import annotations

from types import SimpleNamespace

from app.coach.verify import VerifyContext, _round_mismatches


def ctx(**rounds: int) -> VerifyContext:
    """Findings keyed by id with only what the check reads; "M7_F6" stands for "M7:F6"."""
    return VerifyContext(findings={k.replace("_", ":"): SimpleNamespace(round=r) for k, r in rounds.items()})


def test_a_round_that_is_not_the_cited_findings_round_is_an_error():
    c = ctx(M7_F6=18, M7_F1=3)
    text = "You blinded a teammate in B site during round 18 [M7:F6], and in T upper during round 3 [M7:F6]."
    errors = _round_mismatches(text, c)
    assert len(errors) == 1 and "round 3" in errors[0] and "M7:F6" in errors[0] and "round 18" in errors[0]
    assert _round_mismatches(text.replace("round 3 [M7:F6]", "round 3 [M7:F1]"), c) == []


def test_several_ids_pass_when_one_of_them_has_the_round():
    c = ctx(M2_F13=13, M2_F16=18)
    assert _round_mismatches("You did it in rounds 13 and 18 [M2:F13, M2:F16].", c) == []


def test_polish_and_ordinal_forms_are_read():
    c = ctx(F3=5, F9=9)
    assert _round_mismatches("Zginąłeś w rundzie 5 [F3] oraz w 9. rundzie [F9].", c) == []
    assert len(_round_mismatches("Zginąłeś w rundzie 7 [F3].", c)) == 1


def test_a_round_in_an_earlier_sentence_or_no_round_at_all_is_not_checked():
    c = ctx(F3=5, F9=9)
    assert _round_mismatches("Round 5 went badly. Later you flashed your team [F9].", c) == []
    assert _round_mismatches("You died alone on A site [F3] and with a knowledge card [K12345].", c) == []
