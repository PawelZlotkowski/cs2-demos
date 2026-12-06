"""Moment picks that only break the clip rules are fitted to them in code (1 Dec 2026: both model
attempts failed on an overlap and two good plays, and the ranker's picks replaced the coach's)."""

from __future__ import annotations

import asyncio
import json

import pytest

from app.coach import jobs as jobs_mod
from app.coach.agent import TraceWriter
from app.coach.backends import InProcessTools
from app.coach.jobs import CoachJobs, SelectionOutcome
from app.coach.llm_client import LLMError, MockLLMClient
from app.coach.verify import repair_moments, verify_moments
from app.models.contracts import Finding
from app.processing import pipeline as pipe_mod
from app.repositories.matches import repo


def finding(fid: str, kind: str, template: str, rnd: int, t: float, severity: float, **kw) -> Finding:
    return Finding(id=fid, detector=template.split(".")[0], template=template, kind=kind, round=rnd, t=t, tick=1000,
                   player_id="p", zone="Mid", severity=severity, evidence={}, summary=f"{template} in Mid.", **kw)


# Like match-3f103ad76076: the round 19 multi-kill lasts 16 s, so its clip reaches back over the flash
FINDINGS = [
    finding("F1", "good", "good_plays.utility_damage", 5, 11.4, 0.5),
    finding("F2", "good", "good_plays.multi_kill", 7, 34.7, 0.55),
    finding("F3", "mistake", "dry_peek", 12, 30.0, 0.7),
    finding("F4", "mistake", "team_flash", 19, 25.2, 0.65),
    finding("F5", "good", "good_plays.multi_kill", 19, 43.3, 0.6, span=(27.1, 43.3)),
    finding("F6", "good", "good_plays.trade_kill", 22, 60.0, 0.45),
    finding("F7", "mistake", "unused_utility", 22, 79.8, 0.8),
]


def pick(fid: str) -> dict:
    f = next(x for x in FINDINGS if x.id == fid)
    return {"round": f.round, "t0": max(0.0, f.t - 5), "t1": f.t + 3, "findingIds": [fid], "kind": f.kind,
            "pickedBecause": f"[{fid}] {f.summary}"}


# The model's answer: six valid picks, but moment 6 overlaps moment 2 and only two good plays are left
NEAR_MISS = [pick("F7"), pick("F4"), pick("F3"), pick("F1"), pick("F2"), pick("F5")]


def test_near_miss_keeps_the_stronger_pick_and_fills_the_missing_good_play():
    assert verify_moments(NEAR_MISS, FINDINGS).errors == [
        "Moment 6: overlaps the clip window of moment 2.", "Include at least 3 good plays; got 2."]
    picks, notes = repair_moments(NEAR_MISS, FINDINGS)
    assert notes == ["dropped moment 6 (overlaps the clip window of moment 2)", "added F6 as a good play"]
    check = verify_moments(picks, FINDINGS)
    assert check.ok, check.errors
    assert sorted(m.finding_ids[0] for m in check.moments) == ["F1", "F2", "F3", "F4", "F6", "F7"]


def test_a_required_kind_displaces_an_optional_review_pick():
    """Like match-dbf0a91c5637: the third good play overlaps a review moment the model chose."""
    fs = [
        finding("F1", "mistake", "unused_utility", 5, 39.0, 0.8),
        finding("F2", "context", "opening_duel.lost", 6, 18.5, 0.6),
        finding("F3", "good", "good_plays.multi_kill", 15, 65.8, 0.5, span=(49.3, 65.8)),
        finding("F4", "good", "good_plays.multi_kill", 16, 24.5, 0.5, span=(15.7, 24.5)),
        finding("F5", "context", "team_flash", 18, 41.0, 0.65),
        finding("F6", "good", "good_plays.multi_kill", 18, 64.9, 0.5, span=(28.7, 64.9)),
    ]
    model = [{"round": f.round, "t0": max(0.0, f.t - 5), "t1": f.t + 3, "findingIds": [f.id],
              "kind": "review" if f.kind == "context" else f.kind, "pickedBecause": f"[{f.id}] x"} for f in fs[:5]]
    picks, notes = repair_moments(model, fs)
    assert notes == ["added F6 as a good play", "dropped moment 5 (overlaps the clip window of F6)"]
    assert verify_moments(picks, fs).ok


def test_a_finding_shared_by_two_picks_stays_with_the_kind_that_needs_it():
    """Run on 1 Dec: the model cited mistake F4 in a good moment too; the match has only two mistakes."""
    fs = [f for f in FINDINGS if f.id != "F3"]  # mistakes left: F4 and F7
    shared = {**pick("F5"), "t0": 20.2, "findingIds": ["F4", "F5"], "pickedBecause": "[F5] Got 3 kills."}
    model = [pick("F1"), pick("F2"), shared, pick("F4"), pick("F7")]
    picks, notes = repair_moments(model, fs)
    assert notes == ["dropped moment 3 (repeats findings from moment 4)", "added F6 as a good play"]
    assert verify_moments(picks, fs).ok


def test_a_window_is_tidied_around_its_lead_finding():
    """Run 6 on 1 Dec: the model stretched a window to show a whole multi-kill (code widens it anyway),
    and cited the duel that started it, outside the lead's window."""
    duel = finding("F8", "context", "opening_duel.won", 22, 30.0, 0.5)
    stretched = {**pick("F6"), "t0": 25.0, "t1": 63.0, "findingIds": ["F6", "F8"]}
    model = [pick("F7"), pick("F4"), pick("F3"), pick("F1"), pick("F2"), stretched]
    picks, notes = repair_moments(model, FINDINGS + [duel])
    assert notes == ["set the window of moment 6 to 55.0-63.0 s", "removed F8 from moment 6 (outside its window)"]
    assert verify_moments(picks, FINDINGS + [duel]).ok
    # A pick whose only reason is the stray finding stays unusable
    assert repair_moments([{**stretched, "pickedBecause": "[F8] Won the duel."}, *model[:5]], FINDINGS + [duel]) is None


def test_a_pick_wrong_on_its_own_is_not_repaired():
    assert repair_moments([{**pick("F7"), "findingIds": ["F99"]}, *NEAR_MISS[1:]], FINDINGS) is None
    assert repair_moments([{**pick("F1"), "kind": "mistake"}, *NEAR_MISS[1:]], FINDINGS) is None
    assert repair_moments([], FINDINGS) is None


# --- the selection job ---


@pytest.fixture
def near_miss_match(analysed, monkeypatch):
    mid, pid = analysed
    monkeypatch.setattr(repo.analysis, "findings", lambda match_id, player_id, **kw: FINDINGS)
    return mid, pid


def run(responses, tmp_path, mid, pid, llm=None) -> tuple[SelectionOutcome, MockLLMClient, dict]:
    llm = llm or MockLLMClient(responses)
    jobs = CoachJobs(repo, llm=llm, tools_factory=InProcessTools, traces=TraceWriter(tmp_path / "traces"))
    out = asyncio.run(jobs.select_moments(mid, pid))
    trace = [json.loads(line) for p in (tmp_path / "traces").glob("*.jsonl") for line in p.read_text().splitlines()][0]
    return out, llm, trace


def test_repaired_picks_stay_the_coach_s_after_one_model_run(near_miss_match, tmp_path):
    mid, pid = near_miss_match
    out, llm, trace = run([json.dumps({"moments": NEAR_MISS})], tmp_path, mid, pid)
    assert (out.source, out.reason) == ("agent", "repaired") and len(llm.requests) == 1
    assert llm.requests[0]["thinking"] is True and llm.requests[0]["thinking_budget"] == jobs_mod.SELECT_THINKING_BUDGET
    stored = repo.analysis.moments(mid, pid)
    assert {m.source for m in stored} == {"agent"} and "F6" in {m.finding_ids[0] for m in stored}
    assert trace["source"] == "agent" and trace["repaired"] == ["dropped moment 6 (overlaps the clip window of moment 2)",
                                                                "added F6 as a good play"]
    assert trace["attempts"][0]["errors"] and trace["attempts"][0]["repairErrors"] == []


def test_a_repair_that_still_fails_keeps_the_ranker_without_asking_again(near_miss_match, tmp_path, monkeypatch):
    mid, pid = near_miss_match
    before = repo.analysis.moments(mid, pid)
    monkeypatch.setattr(jobs_mod, "repair_moments", lambda picks, findings: (picks[:1], ["kept one"]))
    out, llm, trace = run([json.dumps({"moments": NEAR_MISS})], tmp_path, mid, pid)
    assert (out.source, out.reason) == ("ranker", "rules") and len(llm.requests) == 1
    assert repo.analysis.moments(mid, pid) == before and trace["attempts"][0]["repairErrors"]


def test_unusable_output_is_asked_again_then_falls_back(near_miss_match, tmp_path):
    mid, pid = near_miss_match
    unknown = json.dumps({"moments": [{**pick("F7"), "findingIds": ["F99"]}, *NEAR_MISS[1:]]})
    out, llm, _ = run([unknown, "not json"], tmp_path, mid, pid)
    assert (out.source, out.reason) == ("ranker", "rules") and len(llm.requests) == 2
    assert "F99" in llm.requests[1]["messages"][-1]["content"]


def test_the_thinking_budget_reaches_llama_server_only_when_thinking():
    import httpx

    from app.coach.llm_client import LLMClient

    sent: list[dict] = []

    def reply(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}]})

    llm = LLMClient(base_url="http://llm/v1", model="gemma-test", transport=httpx.MockTransport(reply))
    llm.chat([{"role": "user", "content": "hi"}], thinking=True, thinking_budget=2048)
    llm.chat([{"role": "user", "content": "hi"}], thinking=False, thinking_budget=2048)
    assert sent[0]["thinking_budget_tokens"] == 2048 and "thinking_budget_tokens" not in sent[1]


def test_a_dead_server_is_reported_as_unavailable(near_miss_match, tmp_path):
    class Down(MockLLMClient):
        def chat(self, messages, **kw):
            raise LLMError("Model server unreachable")

    out, _, _ = run([], tmp_path, *near_miss_match, llm=Down([]))
    assert (out.source, out.reason) == ("ranker", "unavailable")


# --- the processing stage says why ---


@pytest.mark.parametrize("reason, text", [
    ("agent", "picked by the coach"),
    ("repaired", "picked by the coach, adjusted to the clip rules"),
    ("rules", "picked by code: the coach's picks broke the clip rules"),
    ("unavailable", "picked by code: the coach model was unavailable"),
])
def test_stage_text_carries_the_selection_reason(analysed, monkeypatch, reason, text):
    mid, pid = analysed
    n = len(repo.analysis.moments(mid, pid))

    class Jobs:
        async def select_moments(self, match_id, player_id):
            return SelectionOutcome([], "agent" if reason in ("agent", "repaired") else "ranker", reason=reason)

    monkeypatch.setattr(pipe_mod, "coach_jobs", lambda _repo: Jobs())
    pipe_mod.pipeline._select_safe(mid, pid)
    assert pipe_mod.pipeline._selection_detail(mid, pid) == f"{n} moments {text}"


def test_stage_text_after_a_restart_names_only_what_is_known(analysed):
    mid, pid = analysed
    repo.get(mid).pop("selection", None)
    assert pipe_mod.pipeline._selection_detail(mid, pid).endswith("moments picked by code")
