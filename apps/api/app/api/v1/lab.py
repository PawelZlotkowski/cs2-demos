"""Labelling, traces, evaluation and the training dataset. Admins and labellers."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.api.v1.deps import require_analysis, require_lab
from app.auth.deps import require_admin, require_role
from app.models.contracts import (
    ABPair,
    ABRatingRequest,
    DatasetPage,
    DatasetReviewRequest,
    EvalSummary,
    MomentPicks,
    RoundLabel,
    TraceDetail,
    TracePage,
)
from app.models.lab import DatasetExport, LabBookmark, LabelsSummary, MomentPicksResult
from app.repositories.extras import extras
from app.repositories.matches import repo
from app.services import dataset, evaluation, labels
from app.services.traces import get_trace, list_traces


def _name(labeller: str) -> str:
    try:
        return labels.check_name(labeller)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


router = APIRouter(tags=["Lab"], dependencies=[Depends(require_role("admin", "labeller")), Depends(require_lab)])


@router.get("/lab/labels/summary", response_model=LabelsSummary, response_model_exclude_unset=True)
def labels_summary(a: str | None = None, b: str | None = None) -> dict[str, Any]:
    return labels.summary(_name(a) if a else None, _name(b) if b else None)


@router.get("/lab/matches/{match_id}/players/{player_id}/labels", response_model=list[RoundLabel])
def round_labels(match_id: str, player_id: str, labeller: str) -> list[RoundLabel]:
    require_analysis(match_id, player_id)
    return labels.read_rounds(match_id, player_id, _name(labeller))


@router.put("/lab/labels", response_model=RoundLabel)
def save_round_label(body: RoundLabel) -> RoundLabel:
    require_analysis(body.match_id, body.player_id)
    _name(body.labeller)
    known = {f.id for f in repo.analysis.findings(body.match_id, body.player_id, round_no=body.round)}
    unknown = [v.finding_id for v in body.findings if v.finding_id not in known]
    if unknown:
        raise HTTPException(status_code=400, detail=f"Not findings of round {body.round}: {', '.join(unknown)}.")
    return labels.save_round(body)


@router.get("/lab/matches/{match_id}/players/{player_id}/picks", response_model=MomentPicksResult)
def moment_picks(match_id: str, player_id: str, labeller: str) -> dict[str, Any]:
    """The labeller's own picks, and the score against the coach's only once they are saved (blind)."""
    require_analysis(match_id, player_id)
    picks = labels.read_picks(match_id, player_id, _name(labeller))
    if picks is None:
        return {"picks": None, "score": None}
    return {
        "picks": picks.model_dump(by_alias=True),
        "score": labels.score_picks(picks, repo.analysis.moments(match_id, player_id)),
    }


@router.put("/lab/picks", response_model=MomentPicksResult)
def save_moment_picks(body: MomentPicks) -> dict[str, Any]:
    require_analysis(body.match_id, body.player_id)
    _name(body.labeller)
    labels.save_picks(body)
    return moment_picks(body.match_id, body.player_id, body.labeller)


@router.get("/lab/bookmarks", response_model=list[LabBookmark])
def lab_bookmarks() -> list[dict[str, Any]]:
    """Every note players left: moments they cared about, for moment-selection evaluation."""
    return extras().all_bookmarks()


@router.get("/lab/eval", response_model=EvalSummary)
def lab_eval() -> EvalSummary:
    return evaluation.eval_summary()


@router.get("/lab/eval/pair", response_model=ABPair | None)
def lab_eval_pair() -> ABPair | None:
    return evaluation.ab_pair()


@router.post("/lab/eval/ratings", status_code=204)
def lab_eval_rate(body: ABRatingRequest) -> Response:
    extras().add_rating(body.a, body.b, body.winner, body.rater)
    return Response(status_code=204)


@router.get("/lab/dataset", response_model=DatasetPage)
def lab_dataset(
    job: str | None = None,
    pending: bool = False,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> DatasetPage:
    return dataset.page(job=job, pending=pending, limit=limit, offset=offset)


@router.put("/lab/dataset/{example_id}", status_code=204)
def lab_review_example(example_id: str, body: DatasetReviewRequest) -> Response:
    if body.verdict == "edit" and not (body.text or "").strip():
        raise HTTPException(status_code=400, detail="An edit needs the new text.")
    ex = next((e for e, _m in dataset.examples() if e.id == example_id), None)
    if ex is None:
        raise HTTPException(status_code=404, detail="Example not found.")
    if body.verdict == "edit":
        problem = dataset.edit_problem(ex, body.text or "")
        if problem:
            raise HTTPException(status_code=400, detail=problem)
    extras().review_example(example_id, body.verdict, body.text if body.verdict == "edit" else None, body.reviewer)
    return Response(status_code=204)


@router.post("/lab/dataset/export", response_model=DatasetExport, dependencies=[Depends(require_admin)])
def lab_export_dataset() -> dict[str, Any]:
    counts = dataset.export()
    return {"folder": str(dataset.dataset_dir()), "counts": counts}


@router.get("/lab/traces", response_model=TracePage)
def lab_traces(
    job: str | None = None,
    match_id: str | None = Query(None, alias="matchId"),
    source: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> TracePage:
    return list_traces(job=job, match_id=match_id, source=source, limit=limit, offset=offset)


@router.get("/lab/traces/{trace_id}", response_model=TraceDetail)
def lab_trace(trace_id: str) -> TraceDetail:
    trace = get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace
