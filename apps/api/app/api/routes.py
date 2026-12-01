import asyncio
import json
import re
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, StreamingResponse

from app.auth.deps import current_user
from app.auth.store import users
from app.core.config import settings
from app.services.gpu import JobCancelled, QueueFull, gpu
from app.core.validation import UPLOAD_REJECT_MESSAGE, is_allowed_demo_filename
from app.models.contracts import (
    REPLAY_READY_STATUSES,
    AskRequest,
    CoachAskRequest,
    CoachLanguage,
    ClipManifest,
    CoachRequest,
    CoachResponse,
    EventsPage,
    ExplainRequest,
    Finding,
    Match,
    MatchStatus,
    Moment,
    MomentClip,
    MomentExplanation,
    ReviewWrapUp,
    PlayerSelectRequest,
    ReplayEvent,
    RoundClip,
    RoundReplay,
    RoundStats,
    RoundSummary,
    SelectedMoment,
    StatusResponse,
    UploadResponse,
)
from app.processing import pipeline as pipeline_module
from app.processing.pipeline import PlayerSelectionError, pipeline
from app.processing.moment_clips import list_moment_clips, moment_clip_file, moment_recorder
from app.processing.video_clips import clip_file, find_clip, get_or_init_manifest
from app.coach.tools import player_match_refs
from app.coach.evidence import answer_evidence_version, cited_matches
from app.coach.jobs import is_howto
from app.repositories.matches import repo
from app.services.coach import coach_service

router = APIRouter()


def _replay_ready(record: dict) -> bool:
    return bool(record.get("is_sample")) or record["status"] in REPLAY_READY_STATUSES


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


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/analysis-policy")
def analysis_policy() -> dict:
    from app.analysis.policy import policy_description

    return policy_description(settings.analysis_profile)


UPLOAD_CHUNK = 1024 * 1024
DEMO_MAGICS = (b"\x28\xb5\x2f\xfd", b"PBDEMS2\x00")  # zstd frame, CS2 demo


@router.post("/matches/upload", response_model=UploadResponse)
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


@router.get("/matches/{match_id}/clips", response_model=ClipManifest)
def get_clips(match_id: str) -> ClipManifest:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    if not _replay_ready(record):
        raise HTTPException(status_code=409, detail="Match is still processing.")
    manifest = get_or_init_manifest(match_id)
    if not manifest:
        raise HTTPException(status_code=404, detail="No clip manifest for this match.")
    return manifest


@router.get("/matches/{match_id}/clips/{round_id}.mp4")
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


@router.get("/matches/{match_id}/clips/{round_id}", response_model=RoundClip)
def get_round_clip(match_id: str, round_id: str) -> RoundClip:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    clip = find_clip(match_id, round_id)
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found.")
    return clip


@router.get("/matches/{match_id}/rounds", response_model=list[RoundSummary])
def list_rounds(match_id: str) -> list[RoundSummary]:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    if not _replay_ready(record):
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
    if not _replay_ready(record):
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


# --- Coach analysis (AI Coach plan §3, tasks T12–T13) ---


@router.post("/matches/{match_id}/player", response_model=StatusResponse)
def select_player(match_id: str, body: PlayerSelectRequest) -> StatusResponse:
    """Choose the player to coach; runs the detectors for them."""
    try:
        pipeline.select_player(match_id, body.player_id, language=body.language, focus=body.focus)
    except PlayerSelectionError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    return pipeline.status_response(match_id)


@router.post("/matches/{match_id}/retry", response_model=StatusResponse)
def retry_processing(match_id: str) -> StatusResponse:
    """Start a failed match again from its stored upload (the coach-only re-run is /rerun)."""
    try:
        pipeline.retry(match_id)
    except PlayerSelectionError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    return pipeline.status_response(match_id)


def _on_gpu(kind: str, match_id: str, player_id: str, job):
    """Runs model work in the pipeline's GPU queue; sync routes wait in a worker thread, not the event loop."""
    from app.coach.jobs import run_sync

    try:
        with gpu.slot(kind, match_id=match_id, player_id=player_id):
            return run_sync(job())
    except JobCancelled as exc:
        raise HTTPException(status_code=503, detail="The coach job was cancelled. Try again.") from exc


def _require_analysis(match_id: str, player_id: str) -> None:
    if not repo.get(match_id):
        raise HTTPException(status_code=404, detail="Match not found.")
    if not repo.analysis.has_analysis(match_id, player_id):
        raise HTTPException(status_code=404, detail="No analysis for that player yet.")


@router.get("/matches/{match_id}/players/{player_id}/findings", response_model=list[Finding])
def list_findings(
    match_id: str,
    player_id: str,
    round_no: int | None = Query(None, alias="round"),
    kind: str | None = None,
    detector: str | None = None,
) -> list[Finding]:
    _require_analysis(match_id, player_id)
    return repo.analysis.findings(match_id, player_id, round_no=round_no, kind=kind, detector=detector)


@router.get("/matches/{match_id}/players/{player_id}/round-stats", response_model=list[RoundStats])
def list_round_stats(match_id: str, player_id: str) -> list[RoundStats]:
    _require_analysis(match_id, player_id)
    return repo.analysis.round_stats(match_id, player_id)


@router.get("/matches/{match_id}/players/{player_id}/moments", response_model=list[SelectedMoment])
def list_player_moments(match_id: str, player_id: str) -> list[SelectedMoment]:
    _require_analysis(match_id, player_id)
    return repo.analysis.moments(match_id, player_id)


# --- Coach agent (AI Coach plan §6.2, tasks T25–T27) ---


@router.get(
    "/matches/{match_id}/players/{player_id}/moments/{moment_id}/explanation",
    response_model=MomentExplanation,
)
def get_moment_explanation(
    match_id: str, player_id: str, moment_id: str, lang: CoachLanguage = "en"
) -> MomentExplanation:
    """Analysis-tab text for a moment: stored, or written now (model or templates)."""
    _require_analysis(match_id, player_id)
    stored = repo.analysis.explanation(match_id, player_id, moment_id, lang)
    if stored:
        return stored
    if not any(m.id == moment_id for m in repo.analysis.moments(match_id, player_id)):
        raise HTTPException(status_code=404, detail="Moment not found.")
    return _on_gpu("explain", match_id, player_id, lambda: pipeline_module.coach_jobs(repo).explain(match_id, player_id, moment_id, lang))


@router.post(
    "/matches/{match_id}/players/{player_id}/rounds/{round_no}/explain",
    response_model=MomentExplanation,
)
def explain_round(
    match_id: str, player_id: str, round_no: int, body: ExplainRequest | None = None, refresh: bool = False
) -> MomentExplanation:
    """On-demand analysis of any round (plan §3 step 9). Cached per language."""
    _require_analysis(match_id, player_id)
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
    _require_analysis(match_id, player_id)
    stored = repo.analysis.explanation(match_id, player_id, "summary", lang)
    return stored or _on_gpu("review", match_id, player_id, lambda: pipeline_module.coach_jobs(repo).review(match_id, player_id, "summary", lang))


@router.get("/matches/{match_id}/players/{player_id}/review/wrapup", response_model=ReviewWrapUp)
def get_review_wrapup(match_id: str, player_id: str, lang: CoachLanguage = "en") -> ReviewWrapUp:
    """End of the review (design plan item 3): what went well, what to fix, one drill per mistake type."""
    from app.coach.review import practice_drills

    _require_analysis(match_id, player_id)
    stored = repo.analysis.explanation(match_id, player_id, "wrapup", lang)
    text = stored or _on_gpu("review", match_id, player_id, lambda: pipeline_module.coach_jobs(repo).review(match_id, player_id, "wrapup", lang))
    a = repo.analysis
    return ReviewWrapUp(
        explanation=text,
        drills=practice_drills(a.moments(match_id, player_id), a.findings(match_id, player_id)),
    )


@router.get("/matches/{match_id}/players/{player_id}/clips", response_model=list[MomentClip])
def list_player_clips(match_id: str, player_id: str) -> list[MomentClip]:
    """First-person clips of the player: the coach's moments, on-demand rounds and agent requests."""
    _require_analysis(match_id, player_id)
    clips = list_moment_clips(match_id, player_id)
    if any(c.status in ("queued", "recording") for c in clips):
        # Picks up jobs left behind by a restart; a no-op while one is running
        moment_recorder.enqueue(match_id, player_id)
    return clips


@router.get("/matches/{match_id}/players/{player_id}/clips/{clip_id}.mp4")
def stream_player_clip(match_id: str, player_id: str, clip_id: str, download: bool = False) -> FileResponse:
    """The clip; ``?download=1`` saves it under the moment's label (doc 29 R16)."""
    _require_analysis(match_id, player_id)
    clip = next((c for c in list_moment_clips(match_id, player_id) if c.id == clip_id), None)
    if not clip or clip.status != "ready":
        raise HTTPException(status_code=404, detail="Clip not found.")
    return FileResponse(
        moment_clip_file(match_id, clip_id),
        media_type="video/mp4",
        filename=clip_download_name(match_id, player_id, clip) if download else f"{match_id}-{clip_id}.mp4",
        content_disposition_type="attachment" if download else "inline",
    )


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


@router.post("/matches/{match_id}/players/{player_id}/clips/{clip_id}/retry", response_model=MomentClip)
def retry_player_clip(match_id: str, player_id: str, clip_id: str) -> MomentClip:
    """Record a failed clip again (for example after starting Steam)."""
    _require_analysis(match_id, player_id)
    if not any(c.id == clip_id for c in list_moment_clips(match_id, player_id)):
        raise HTTPException(status_code=404, detail="Clip not found.")
    repo.analysis.set_clip_status(clip_id, "queued")
    moment_recorder.enqueue(match_id, player_id)
    return next(c for c in list_moment_clips(match_id, player_id) if c.id == clip_id)


@router.get("/knowledge/{passage_id}")
def get_knowledge(passage_id: str) -> dict:
    """One knowledge passage, for [K..] citation tokens in the Studio."""
    from app.rag.index import default_index
    from app.rag.ingest import shown_text

    passage = default_index().get(passage_id)
    if passage is None:
        raise HTTPException(status_code=404, detail="Passage not found.")
    return {"id": passage.id, "title": passage.title, "map": passage.map, "source": passage.source, "text": shown_text(passage.text)}


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/matches/{match_id}/players/{player_id}/ask")
async def ask_coach(match_id: str, player_id: str, body: AskRequest, request: Request) -> StreamingResponse:
    """Ask tab over server-sent events.

    ``step`` events report each tool call while the coach looks things up;
    one ``answer`` event carries the verified answer (or the template
    fallback, ``source: "template"``). Unverified text is never streamed.
    """
    _require_analysis(match_id, player_id)
    return _ask_stream(
        lambda on_step: pipeline_module.coach_jobs(repo).ask(match_id, player_id, body, on_step=on_step),
        f"{match_id} / {player_id}",
        job=AskJob("ask", current_user(request), match_id, player_id, body.question, body.language,
                   answer_evidence_version(match_id, player_id), body.round),
        request=request,
    )


@router.post("/players/{player_id}/ask")
async def ask_coach_across(player_id: str, body: CoachAskRequest, request: Request) -> StreamingResponse:
    """Coach page Ask across all the player's analysed matches (doc 29 R05).

    Same events as the Ask tab. Findings are cited as ``M2:F3``; the answer
    event's ``matches`` maps each ref it cites to its match id, so the page can
    open that match in the Studio, and ``citedFindings`` gives each cited finding's map and round.
    """
    refs = player_match_refs(player_id)
    if not refs:
        raise HTTPException(status_code=404, detail="This player has no analysed matches yet.")

    return _ask_stream(
        lambda on_step: pipeline_module.coach_jobs(repo).ask_across(player_id, body, on_step=on_step),
        player_id,
        lambda outcome: cited_matches(player_id, outcome.citations),
        job=AskJob("ask_across", current_user(request), None, player_id, body.question, body.language,
                   answer_evidence_version(None, player_id)),
        request=request,
    )


@router.post("/coach/ask")
async def ask_coach_no_player(body: CoachAskRequest, request: Request) -> StreamingResponse:
    """Coach page Ask before the user has an analysed match: how-to questions from the knowledge cards.

    Same events as ``/players/{id}/ask``, through the same GPU queue. The answer is not saved:
    Ask history is kept per player (``ask_messages.player_id`` is required).
    """
    return _ask_stream(
        lambda on_step: pipeline_module.coach_jobs(repo).ask_across(None, body, on_step=on_step),
        "no player",
        job=AskJob("ask_across", current_user(request), None, None, body.question, body.language, ""),
        request=request,
    )


@dataclass
class AskJob:
    kind: str
    user: dict
    match_id: str | None
    player_id: str | None  # None: the Coach page before any analysed match
    question: str
    language: str
    evidence_version: str
    round: int | None = None


ASK_HEARTBEAT_S = 10  # seconds of silence between keep-alive comments on an Ask stream


def _ask_stream(run, label: str, extra=None, *, job: AskJob, request: Request) -> StreamingResponse:
    """Waits for the GPU queue (one Ask per user), streams, and keeps the question and answer (A09).

    When the client goes away before the answer (Stop, a closed tab), the question is abandoned: a
    queued job is cancelled; a running one stops at its next tool step, because the model call in
    flight runs in a worker thread and cannot be interrupted. Either way the user's Ask lock is
    released at once, so the next question queues behind it, and nothing is saved to history.
    """
    user_id = job.user["id"]
    if gpu.has_ask(user_id):
        raise HTTPException(status_code=429, detail="The coach is still answering your last question.")
    queue: asyncio.Queue[str | None] = asyncio.Queue()
    held: list = []  # the GPU job once it started
    abandoned = False

    async def on_step(step: dict) -> None:
        if abandoned:
            raise asyncio.CancelledError  # stop the agent between model calls; the GPU slot is freed on the way out
        await queue.put(_sse("step", {"tool": step["tool"], "ms": step["ms"], "error": step["error"]}))

    def abandon(task: asyncio.Task) -> None:
        nonlocal abandoned
        abandoned = True
        if held:
            held[0].user_id = None  # no longer counts as this user's Ask, but keeps the GPU until it stops
        else:
            task.cancel()  # still waiting for the GPU: aslot marks it cancelled

    async def work() -> None:
        try:
            async with gpu.aslot(job.kind, match_id=job.match_id, player_id=job.player_id, user_id=user_id) as slot:
                held.append(slot)
                if slot.started_at and slot.started_at - slot.created_at > 1:
                    await on_step({"tool": "queue", "ms": int((slot.started_at - slot.created_at) * 1000), "error": None})
                outcome = await run(on_step)
            if abandoned:
                return
            # An answer that cites only knowledge cards (a how-to answer) does not depend on match evidence;
            # without this a match being analysed in the background threw away every Coach page answer.
            match_free = all(c.startswith("K") for c in outcome.citations) and (
                bool(outcome.citations) or is_howto(job.question)
            )
            # With no player there is no match evidence to change, and no player to keep the answer under
            if job.player_id and not match_free and job.evidence_version != answer_evidence_version(job.match_id, job.player_id):
                await queue.put(_sse('error', {'detail': 'The analysis changed while answering. Reload the review and ask again.'}))
                return
            message_id = None
            try:
                if job.player_id:
                    message_id = users().add_ask(user_id, job.match_id, job.player_id, job.question, outcome.answer,
                                                 list(outcome.citations), outcome.source, job.language, job.evidence_version,
                                                 round_no=job.round)
            except Exception:  # noqa: BLE001 - history is best effort
                pass
            await queue.put(
                _sse(
                    "answer",
                    {
                        "answer": outcome.answer,
                        "citations": outcome.citations,
                        "source": outcome.source,
                        "verified": outcome.source == "agent",
                        "messageId": message_id,
                        **(extra(outcome) if extra else {}),
                    },
                )
            )
        except QueueFull as exc:
            await queue.put(_sse("error", {"detail": str(exc)}))
        except Exception:  # pragma: no cover - logged, reported to the client
            import logging

            logging.getLogger(__name__).exception("Ask failed for %s", label)
            await queue.put(_sse("error", {"detail": "The coach could not answer. Check the server log."}))
        finally:
            await queue.put(None)

    async def events():
        task = asyncio.create_task(work())
        finished = False
        idle = 0
        try:
            while True:
                try:
                    item = await asyncio.wait_for(queue.get(), 1)
                except TimeoutError:
                    # Nothing is sent while the model thinks, so a closed connection only shows when asked
                    if await request.is_disconnected():
                        return
                    idle += 1
                    if idle == 2 and not held:
                        # Still queued behind another GPU job (a match being analysed can hold it for minutes)
                        yield _sse("step", {"tool": "waiting", "ms": 0, "error": None})
                    elif idle % ASK_HEARTBEAT_S == 0:
                        # The web proxy drops a stream that stays silent for 30 s, which left the page on
                        # "Thinking…" for ever; an SSE comment keeps it open and the client ignores it
                        yield ": keep-alive\n\n"
                    continue
                if item is None:
                    finished = True
                    return
                yield item
        finally:
            if finished:
                await task
            else:
                abandon(task)

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})


# --- Legacy coaching stubs (unused by replay MVP) ---


@router.get("/matches/{match_id}/moments", response_model=list[Moment])
def list_moments(match_id: str) -> list[Moment]:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    if not _replay_ready(record):
        return []
    return [Moment.model_validate(m) for m in record.get("moments") or []]


@router.get("/matches/{match_id}/moments/{moment_id}", response_model=Moment)
def get_moment(match_id: str, moment_id: str) -> Moment:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    moment = next((m for m in (record.get("moments") or []) if m["id"] == moment_id), None)
    if not moment:
        raise HTTPException(status_code=404, detail="Moment not found.")
    return Moment.model_validate(moment)


@router.post("/matches/{match_id}/coach", response_model=CoachResponse)
def coach(match_id: str, body: CoachRequest) -> CoachResponse:
    """Scripted answers for the sample match only; real matches use the Ask tab."""
    record = repo.get(match_id)
    if not record or not record.get("is_sample"):
        raise HTTPException(status_code=404, detail="Match not found.")
    return coach_service.answer(record, body)
