"""Coach text for moments, rounds and bookmarks, and the review summary and wrap-up."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.v1.deps import require_analysis
from app.coach.jobs import run_sync, window_target
from app.models.contracts import CoachLanguage, ExplainRequest, MomentExplanation, ReviewWrapUp
from app.processing import pipeline as pipeline_module
from app.processing.moment_clips import moment_recorder
from app.repositories.extras import extras
from app.repositories.matches import repo
from app.services.gpu import gpu, JobCancelled


def _on_gpu(kind: str, match_id: str, player_id: str, job):
    """Runs model work in the pipeline's GPU queue; sync routes wait in a worker thread, not the event loop."""
    from app.coach.jobs import run_sync

    try:
        with gpu.slot(kind, match_id=match_id, player_id=player_id):
            return run_sync(job())
    except JobCancelled as exc:
        raise HTTPException(status_code=503, detail="The coach job was cancelled. Try again.") from exc


WINDOW_BEFORE_S = 6.0  # a bookmark's window: from 6 s before the mark ...


WINDOW_AFTER_S = 4.0  # ... to 4 s after it


router = APIRouter(tags=["Review"])


@router.get(
    "/matches/{match_id}/players/{player_id}/moments/{moment_id}/explanation",
    response_model=MomentExplanation,
)
def get_moment_explanation(
    match_id: str, player_id: str, moment_id: str, lang: CoachLanguage = "en"
) -> MomentExplanation:
    """Analysis-tab text for a moment: stored, or written now (model or templates)."""
    require_analysis(match_id, player_id)
    stored = repo.analysis.explanation(match_id, player_id, moment_id, lang)
    if stored:
        return stored
    if not any(m.id == moment_id for m in repo.analysis.moments(match_id, player_id)):
        raise HTTPException(status_code=404, detail="Moment not found.")
    return _on_gpu("explain", match_id, player_id, lambda: pipeline_module.coach_jobs(repo).explain(match_id, player_id, moment_id, lang))


@router.post(
    "/matches/{match_id}/players/{player_id}/rounds/{round_no}/explanation",
    response_model=MomentExplanation,
)
def explain_round(
    match_id: str, player_id: str, round_no: int, body: ExplainRequest | None = None, refresh: bool = False
) -> MomentExplanation:
    """On-demand analysis of any round (plan §3 step 9). Cached per language."""
    require_analysis(match_id, player_id)
    lang = (body or ExplainRequest()).language
    if not any(s.round == round_no for s in repo.analysis.round_stats(match_id, player_id)):
        raise HTTPException(status_code=404, detail="Round not found for that player.")
    target = f"r{round_no}"
    # Plan §3 step 9: queue a clip of the round's main finding (the recorder picks it up later)
    in_round = repo.analysis.findings(match_id, player_id, round_no=round_no)
    if in_round:
        lead = max(in_round, key=lambda f: f.severity)
        repo.analysis.queue_clip(match_id, player_id, round_no, round(max(0.0, lead.t - 5), 1), round(lead.t + 3, 1))
        moment_recorder.enqueue(match_id, player_id)
    stored = None if refresh else repo.analysis.explanation(match_id, player_id, target, lang)
    return stored or _on_gpu("explain_round", match_id, player_id, lambda: pipeline_module.coach_jobs(repo).explain(match_id, player_id, target, lang))


@router.get("/matches/{match_id}/players/{player_id}/review/summary", response_model=MomentExplanation)
def get_review_summary(match_id: str, player_id: str, lang: CoachLanguage = "en") -> MomentExplanation:
    """The overview's summary of the picked moments (design plan item 2): stored, or written now."""
    require_analysis(match_id, player_id)
    stored = repo.analysis.explanation(match_id, player_id, "summary", lang)
    return stored or _on_gpu("review", match_id, player_id, lambda: pipeline_module.coach_jobs(repo).review(match_id, player_id, "summary", lang))


@router.get("/matches/{match_id}/players/{player_id}/review/wrap-up", response_model=ReviewWrapUp)
def get_review_wrapup(match_id: str, player_id: str, lang: CoachLanguage = "en") -> ReviewWrapUp:
    """End of the review (design plan item 3): what went well, what to fix, one drill per mistake type."""
    from app.coach.review import practice_drills

    require_analysis(match_id, player_id)
    stored = repo.analysis.explanation(match_id, player_id, "wrapup", lang)
    text = stored or _on_gpu("review", match_id, player_id, lambda: pipeline_module.coach_jobs(repo).review(match_id, player_id, "wrapup", lang))
    a = repo.analysis
    return ReviewWrapUp(
        explanation=text,
        drills=practice_drills(a.moments(match_id, player_id), a.findings(match_id, player_id)),
    )


@router.post(
    "/matches/{match_id}/players/{player_id}/bookmarks/{bookmark_id}/explanation", response_model=MomentExplanation
)
def explain_bookmark(
    match_id: str, player_id: str, bookmark_id: str, body: ExplainRequest | None = None
) -> MomentExplanation:
    """Ask about this: the coach explains the note's window, and its clip is queued (plan §3 step 9)."""
    require_analysis(match_id, player_id)
    mark = next((b for b in extras().bookmarks(match_id) if b["id"] == bookmark_id), None)
    if mark is None:
        raise HTTPException(status_code=404, detail="Note not found.")
    lang = (body or ExplainRequest()).language
    t0, t1 = round(max(0.0, mark["t"] - WINDOW_BEFORE_S), 1), round(mark["t"] + WINDOW_AFTER_S, 1)
    repo.analysis.queue_clip(match_id, player_id, mark["round"], t0, t1)
    moment_recorder.enqueue(match_id, player_id)
    target = window_target(mark["round"], t0, t1)
    stored = repo.analysis.explanation(match_id, player_id, target, lang)
    return stored or run_sync(pipeline_module.coach_jobs(repo).explain(match_id, player_id, target, lang))
