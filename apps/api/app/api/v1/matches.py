"""Upload, list, rename and delete matches; processing status, player choice, reruns, versions, sharing, feedback, progress and bookmarks."""

from __future__ import annotations

from typing import Any
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, Response, UploadFile

from app.admin.services import delete_match_everything, PROCESSING
from app.api.v1.deps import match_record, shares_on
from app.auth.deps import audit, current_user
from app.auth.store import users
from app.coach.tools import _map_key
from app.core.config import settings
from app.core.validation import is_allowed_demo_filename, UPLOAD_REJECT_MESSAGE
from app.models.account import (
    FeedbackItem,
    MatchTitle,
    ReviewProgressItem,
    ReviewVersion,
    ReviewVersionRow,
    ShareLink,
    ShareState,
)
from app.models.contracts import (
    Bookmark,
    BookmarkRequest,
    FeedbackRequest,
    Match,
    MatchPatch,
    MatchRow,
    MatchStatus,
    Page,
    PlayerSelectRequest,
    RerunRequest,
    ReviewProgressRequest,
    StatusResponse,
    UploadResponse,
)
from app.processing.pipeline import pipeline, PlayerSelectionError
from app.repositories.extras import extras
from app.repositories.matches import repo
from app.services import progress


UPLOAD_CHUNK = 1024 * 1024


DEMO_MAGICS = (b"\x28\xb5\x2f\xfd", b"PBDEMS2\x00")  # zstd frame, CS2 demo


router = APIRouter(tags=["Matches"])


@router.post("/matches", response_model=UploadResponse, status_code=202)
async def upload_match(request: Request, file: UploadFile = File(...)) -> UploadResponse:
    """Streams the demo to disk in chunks and stops at the size limit (doc 30 S3)."""
    filename = file.filename or ""
    if not is_allowed_demo_filename(filename):
        raise HTTPException(status_code=400, detail=UPLOAD_REJECT_MESSAGE)
    user = current_user(request)
    limit = settings.max_matches_per_user
    if settings.auth_enabled and limit and user["role"] != "admin":
        owned = users().owned_match_ids(user["id"], repo.list_ids())
        if len(owned) >= limit:
            raise HTTPException(status_code=403, detail=f"You have {limit} matches, the most allowed. Delete one first.")
    tmp = repo.upload_dir / f".upload-{uuid.uuid4().hex}"
    size = 0
    head = b""
    too_large = f"File is too large. Maximum upload size is {settings.max_upload_bytes // (1024 * 1024)} MB."
    try:
        with tmp.open("wb") as out:
            while chunk := await file.read(UPLOAD_CHUNK):
                if len(head) < 8:
                    head += chunk[: 8 - len(head)]
                size += len(chunk)
                if size > settings.max_upload_bytes:
                    raise HTTPException(status_code=400, detail=too_large)
                out.write(chunk)
        if size == 0:
            raise HTTPException(status_code=400, detail="Empty file. Choose a demo file to upload.")
        if head.startswith(b"HL2DEMO"):
            raise HTTPException(status_code=400, detail="That is a CS:GO demo. Only CS2 demos are supported.")
        if not any(head.startswith(m) for m in DEMO_MAGICS):
            raise HTTPException(status_code=400, detail=UPLOAD_REJECT_MESSAGE)
        record = repo.create_upload_from_file(filename, tmp)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        tmp.unlink(missing_ok=True)
    users().set_owner(record["id"], user["id"])
    record["requires_setup"] = True
    pipeline.enqueue(record["id"])
    return UploadResponse(
        id=record["id"],
        status=MatchStatus.uploaded,
        filename=filename,
        message="Upload accepted. Reading the player list; confirm your review setup before full parsing.",
    )


@router.get("/matches/{match_id}", response_model=Match)
def get_match(match_id: str) -> Match:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    from app.services.progress import added_when

    return Match.model_validate({**record["match"], "when": added_when(record) or record["match"].get("when")})


@router.get("/matches/{match_id}/status", response_model=StatusResponse)
def get_status(match_id: str) -> StatusResponse:
    if not repo.get(match_id):
        raise HTTPException(status_code=404, detail="Match not found.")
    return pipeline.status_response(match_id)


@router.post("/matches/{match_id}/player", response_model=StatusResponse, status_code=202)
def select_player(match_id: str, body: PlayerSelectRequest) -> StatusResponse:
    """Choose the player to coach; runs the detectors for them."""
    try:
        pipeline.select_player(match_id, body.player_id, language=body.language, focus=body.focus)
    except PlayerSelectionError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    return pipeline.status_response(match_id)


@router.post("/matches/{match_id}/retry", response_model=StatusResponse, status_code=202)
def retry_processing(match_id: str) -> StatusResponse:
    """Start a failed match again from its stored upload (the coach-only re-run is /rerun)."""
    try:
        pipeline.retry(match_id)
    except PlayerSelectionError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    return pipeline.status_response(match_id)


@router.get("/matches/{match_id}/bookmarks", response_model=list[Bookmark])
def list_bookmarks(match_id: str) -> list[Bookmark]:
    match_record(match_id)
    return [Bookmark.model_validate(b) for b in extras().bookmarks(match_id)]


@router.post("/matches/{match_id}/bookmarks", response_model=Bookmark, status_code=201)
def add_bookmark(match_id: str, body: BookmarkRequest) -> Bookmark:
    record = match_record(match_id)
    if not any(r.get("number") == body.round for r in record.get("rounds") or []):
        raise HTTPException(status_code=404, detail="Round not found.")
    return Bookmark.model_validate(extras().add_bookmark(match_id, body.round, body.t, body.note.strip()))


@router.delete("/matches/{match_id}/bookmarks/{bookmark_id}", status_code=204)
def delete_bookmark(match_id: str, bookmark_id: str) -> Response:
    match_record(match_id)
    if not extras().delete_bookmark(match_id, bookmark_id):
        raise HTTPException(status_code=404, detail="Note not found.")
    return Response(status_code=204)


@router.get("/matches", response_model=Page[MatchRow])
def list_matches(
    limit: int = Query(48, ge=1, le=200),
    offset: int = Query(0, ge=0),
    map_name: str | None = Query(None, alias="map", description="Only this map: Ancient, de_ancient and ancient all match."),
) -> Page[MatchRow]:
    """The user's matches, newest first."""
    rows = progress.match_rows()
    if map_name:
        rows = [r for r in rows if _map_key(r.map) == _map_key(map_name)]
    # shortcut: builds every row, then slices; move the slice into the query once a user has thousands of matches
    return Page(items=rows[offset : offset + limit], total=len(rows), limit=limit, offset=offset)


@router.post("/matches/{match_id}/rerun", response_model=StatusResponse, status_code=202)
def rerun_coach(match_id: str, body: RerunRequest | None = None) -> StatusResponse:
    """Review the match again with the model llama-server serves now; the old review is kept.

    Only one model fits on the GPU, so "choosing" the model means starting
    llama-server with it (Settings, System shows which one is served).
    """
    match_record(match_id)
    player_id = repo.analysis.get_player(match_id)
    if not player_id or not repo.analysis.has_analysis(match_id, player_id):
        raise HTTPException(status_code=409, detail="Pick a player for this match first.")
    a = repo.analysis
    old = {
        "moments": [m.model_dump(by_alias=True) for m in a.moments(match_id, player_id)],
        "explanations": [e.model_dump(by_alias=True) for e in a.explanations(match_id, player_id)],
    }
    lang = (body or RerunRequest()).language
    try:
        # Checks the match state before anything is changed
        if repo.get(match_id)["status"] not in (MatchStatus.awaiting_player, MatchStatus.complete):
            raise PlayerSelectionError("The match is still being processed.", 409)
        extras().save_version(match_id, player_id, progress.review_model(match_id, player_id) or "templates", old)
        a.clear_explanations(match_id, player_id)
        pipeline.select_player(match_id, player_id, language=lang, focus=repo.review_options(match_id).get("focus", "overall"))
    except PlayerSelectionError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    return pipeline.status_response(match_id)


@router.get("/matches/{match_id}/versions", response_model=list[ReviewVersionRow])
def review_versions(match_id: str) -> list[dict[str, Any]]:
    """Earlier reviews of the match kept by re-runs, oldest first."""
    match_record(match_id)
    player_id = repo.analysis.get_player(match_id)
    return extras().versions(match_id, player_id) if player_id else []


@router.patch("/matches/{match_id}", response_model=MatchTitle)
def rename_match(match_id: str, body: MatchPatch, request: Request) -> dict[str, Any]:
    match_record(match_id)
    title = (body.title or "").strip() or None
    users().set_title(match_id, title)
    audit(request, "match.rename", match_id, {"title": title})
    return {"id": match_id, "title": title}


@router.delete("/matches/{match_id}", status_code=204)
def delete_match(match_id: str, request: Request) -> Response:
    record = match_record(match_id)
    if record.get("is_sample"):
        raise HTTPException(status_code=400, detail="The sample match cannot be deleted.")
    if record["status"] in PROCESSING:
        # The running job would write the files back after the delete
        raise HTTPException(status_code=409, detail="The match is still processing. Delete it once it has finished.")
    delete_match_everything(match_id)
    audit(request, "match.delete", match_id)
    return Response(status_code=204)


@router.get("/matches/{match_id}/progress", response_model=list[ReviewProgressItem])
def review_progress(match_id: str, user: dict = Depends(current_user)) -> list[dict[str, Any]]:
    match_record(match_id)
    return users().progress(user["id"], match_id)


@router.post("/matches/{match_id}/progress", status_code=204)
def mark_seen(match_id: str, body: ReviewProgressRequest, user: dict = Depends(current_user)) -> Response:
    match_record(match_id)
    users().mark_seen(user["id"], match_id, body.moment_id, body.t)
    return Response(status_code=204)


@router.get("/matches/{match_id}/feedback", response_model=list[FeedbackItem])
def my_feedback(match_id: str, user: dict = Depends(current_user)) -> list[dict[str, Any]]:
    match_record(match_id)
    return users().feedback(user["id"], match_id)


@router.post("/matches/{match_id}/feedback", status_code=204)
def give_feedback(match_id: str, body: FeedbackRequest, user: dict = Depends(current_user)) -> Response:
    match_record(match_id)
    note = (body.note or "").strip() or None
    users().set_feedback(user["id"], match_id, body.target, body.kind, body.verdict, note)
    return Response(status_code=204)


@router.get("/matches/{match_id}/versions/{version_id}", response_model=ReviewVersion)
def review_version(match_id: str, version_id: str) -> dict[str, Any]:
    match_record(match_id)
    version = extras().version(match_id, version_id)
    if version is None:
        raise HTTPException(status_code=404, detail="Version not found.")
    return version


@router.get("/matches/{match_id}/share", response_model=ShareState)
def share_state(match_id: str) -> dict[str, Any]:
    match_record(match_id)
    return {"enabled": settings.share_links, "active": users().share_active(match_id)}


@router.post("/matches/{match_id}/share", response_model=ShareLink, status_code=201)
def share(match_id: str, request: Request, user: dict = Depends(current_user)) -> dict[str, str]:
    shares_on()
    record = match_record(match_id)
    if record.get("is_sample") or not repo.analysis.get_player(match_id):
        raise HTTPException(status_code=409, detail="Review the match before sharing it.")
    token = users().create_share(match_id, user["id"])
    audit(request, "match.share", match_id)
    return {"token": token, "path": f"/r/{token}"}


@router.delete("/matches/{match_id}/share", status_code=204)
def unshare(match_id: str, request: Request) -> Response:
    match_record(match_id)
    users().revoke_share(match_id)
    audit(request, "match.unshare", match_id)
    return Response(status_code=204)
