"""Rounds, the per-round radar replay and the event timeline."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.api.v1.deps import replay_ready
from app.models.contracts import EventsPage, ReplayEvent, RoundReplay, RoundSummary
from app.processing.video_clips import find_clip, get_or_init_manifest
from app.repositories.matches import repo


def _attach_clip(match_id: str, summary: RoundSummary) -> RoundSummary:
    clip = find_clip(match_id, summary.id)
    if clip is None:
        return summary
    return summary.model_copy(update={"clip": clip})


def _attach_replay_clip(match_id: str, replay: RoundReplay) -> RoundReplay:
    clip = find_clip(match_id, replay.round_id)
    if clip is None:
        return replay
    return replay.model_copy(update={"clip": clip})


router = APIRouter(tags=["Replay"])


@router.get("/matches/{match_id}/rounds", response_model=list[RoundSummary])
def list_rounds(match_id: str) -> list[RoundSummary]:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    if not replay_ready(record):
        return []
    # Ensure clip metadata exists for Studio polling
    get_or_init_manifest(match_id)
    return [
        _attach_clip(match_id, RoundSummary.model_validate(r))
        for r in (record.get("rounds") or [])
    ]


@router.get("/matches/{match_id}/rounds/{round_id}", response_model=RoundSummary)
def get_round(match_id: str, round_id: str) -> RoundSummary:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    round_row = next((r for r in (record.get("rounds") or []) if r["id"] == round_id), None)
    if not round_row:
        raise HTTPException(status_code=404, detail="Round not found.")
    return _attach_clip(match_id, RoundSummary.model_validate(round_row))


@router.get("/matches/{match_id}/rounds/{round_id}/replay", response_model=RoundReplay)
def get_round_replay(match_id: str, round_id: str) -> RoundReplay:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    if not replay_ready(record):
        raise HTTPException(status_code=409, detail="Match is still processing.")
    replay = repo.get_round_replay(match_id, round_id)
    if not replay:
        raise HTTPException(status_code=404, detail="Round replay not found.")
    return _attach_replay_clip(match_id, RoundReplay.model_validate(replay))


@router.get("/matches/{match_id}/events", response_model=EventsPage)
def list_events(
    match_id: str,
    from_tick: int | None = Query(None, alias="fromTick"),
    to_tick: int | None = Query(None, alias="toTick"),
    offset: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=2000),
) -> EventsPage:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    events = list(record.get("events") or [])
    if from_tick is not None:
        events = [e for e in events if e["tick"] >= from_tick]
    if to_tick is not None:
        events = [e for e in events if e["tick"] <= to_tick]
    total = len(events)
    page = events[offset : offset + limit]
    return EventsPage(
        matchId=match_id,
        events=[ReplayEvent.model_validate(e) for e in page],
        total=total,
    )
