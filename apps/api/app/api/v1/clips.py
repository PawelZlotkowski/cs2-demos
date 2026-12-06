"""Round gameplay clips and per-moment clips (MP4)."""

from __future__ import annotations

from pathlib import Path
import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.api.docs import media
from app.api.v1.deps import replay_ready, require_analysis
from app.models.contracts import ClipManifest, MomentClip, RoundClip
from app.processing.moment_clips import list_moment_clips, moment_clip_file, moment_recorder
from app.processing.video_clips import clip_file, find_clip, get_or_init_manifest
from app.repositories.matches import repo


def clip_download_name(match_id: str, player_id: str, clip: MomentClip) -> str:
    """"mirage-alex-round-7-dry-peek-0-42.mp4": map, player, round, what happened, round clock."""
    record = repo.get(match_id) or {}
    match = record.get("match") or {}
    player = next((p.get("name") for p in match.get("players") or [] if p.get("id") == player_id), None)
    what = None
    if clip.moment_id:
        moment = next((m for m in repo.analysis.moments(match_id, player_id) if m.id == clip.moment_id), None)
        by_id = {f.id: f for f in repo.analysis.findings(match_id, player_id)}
        lead = next((by_id[i] for i in (moment.finding_ids if moment else []) if i in by_id), None)
        what = (lead.evidence.get("play") if lead and lead.kind == "good" else lead.detector) if lead else None
    t = int(clip.t0)
    parts = [match.get("map"), player, f"round {clip.round}", what, f"{t // 60}-{t % 60:02d}"]
    slug = "-".join(re.sub(r"[^a-z0-9]+", "-", str(p).lower()).strip("-") for p in parts if p)
    return f"{slug or clip.id}.mp4"


router = APIRouter(tags=["Clips"])


@router.get("/matches/{match_id}/clips", response_model=ClipManifest)
def get_clips(match_id: str) -> ClipManifest:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    if not replay_ready(record):
        raise HTTPException(status_code=409, detail="Match is still processing.")
    manifest = get_or_init_manifest(match_id)
    if not manifest:
        raise HTTPException(status_code=404, detail="No clip manifest for this match.")
    return manifest


@router.get("/matches/{match_id}/rounds/{round_id}/clip.mp4", **media("video/mp4", "The clip."))
def stream_round_clip(match_id: str, round_id: str) -> FileResponse:
    """Serve the MP4 before the metadata route so `r1.mp4` is not captured as round_id."""
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    try:
        path: Path = clip_file(match_id, round_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Clip file not found.") from None
    if not path.exists() or path.stat().st_size == 0:
        raise HTTPException(status_code=404, detail="Clip file not found.")
    return FileResponse(
        path,
        media_type="video/mp4",
        filename=f"{round_id}.mp4",
        headers={"Accept-Ranges": "bytes", "Cache-Control": "private, max-age=3600"},
    )


@router.get("/matches/{match_id}/rounds/{round_id}/clip", response_model=RoundClip)
def get_round_clip(match_id: str, round_id: str) -> RoundClip:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    clip = find_clip(match_id, round_id)
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found.")
    return clip


@router.get("/matches/{match_id}/players/{player_id}/clips", response_model=list[MomentClip])
def list_player_clips(match_id: str, player_id: str) -> list[MomentClip]:
    """First-person clips of the player: the coach's moments, on-demand rounds and agent requests."""
    require_analysis(match_id, player_id)
    clips = list_moment_clips(match_id, player_id)
    if any(c.status in ("queued", "recording") for c in clips):
        # Picks up jobs left behind by a restart; a no-op while one is running
        moment_recorder.enqueue(match_id, player_id)
    return clips


@router.get("/matches/{match_id}/players/{player_id}/clips/{clip_id}.mp4", **media("video/mp4", "The clip."))
def stream_player_clip(match_id: str, player_id: str, clip_id: str, download: bool = False) -> FileResponse:
    """The clip; ``?download=1`` saves it under the moment's label (doc 29 R16)."""
    require_analysis(match_id, player_id)
    clip = next((c for c in list_moment_clips(match_id, player_id) if c.id == clip_id), None)
    if not clip or clip.status != "ready":
        raise HTTPException(status_code=404, detail="Clip not found.")
    return FileResponse(
        moment_clip_file(match_id, clip_id),
        media_type="video/mp4",
        filename=clip_download_name(match_id, player_id, clip) if download else f"{match_id}-{clip_id}.mp4",
        content_disposition_type="attachment" if download else "inline",
    )


@router.post("/matches/{match_id}/players/{player_id}/clips/{clip_id}/retry", response_model=MomentClip, status_code=202)
def retry_player_clip(match_id: str, player_id: str, clip_id: str) -> MomentClip:
    """Record a failed clip again (for example after starting Steam)."""
    require_analysis(match_id, player_id)
    if not any(c.id == clip_id for c in list_moment_clips(match_id, player_id)):
        raise HTTPException(status_code=404, detail="Clip not found.")
    repo.analysis.set_clip_status(clip_id, "queued")
    moment_recorder.enqueue(match_id, player_id)
    return next(c for c in list_moment_clips(match_id, player_id) if c.id == clip_id)
