"""Ask the coach (server-sent events), ask history and practice plans."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
import json
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.api.docs import media
from app.api.v1.deps import match_record, require_analysis
from app.auth.deps import current_user
from app.auth.store import users
from app.coach.evidence import answer_evidence_version, citable_versions, cited_matches
from app.coach.jobs import is_howto, run_sync
from app.coach.tools import player_match_refs
from app.models.account import AskHistoryItem
from app.models.contracts import (
    AskRequest,
    CoachAskRequest,
    CoachLanguage,
    PlanTickRequest,
    PracticePlan,
)
from app.processing import pipeline as pipeline_module
from app.repositories.extras import extras
from app.repositories.matches import repo
from app.services.gpu import gpu, QueueFull


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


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
    citable: dict | None = None  # Coach page only: citable_versions() when the question was asked


def _evidence_changed(job: AskJob, citations: list[str]) -> bool:
    """Whether what the answer rests on changed while it was written."""
    if job.citable is None or not all(c.startswith(("M", "K")) for c in citations):
        return job.evidence_version != answer_evidence_version(job.match_id, job.player_id)
    # Coach page: only the matches it cites matter, so a match analysed meanwhile no longer throws the answer away
    now = citable_versions(job.player_id)
    keys = {c.partition(":")[0] if c.startswith("M") else "K" for c in citations}
    return any(job.citable.get(k) != now.get(k) for k in keys)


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
            if job.player_id and not match_free and _evidence_changed(job, list(outcome.citations)):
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


def _with_ticks(plan: PracticePlan) -> PracticePlan:
    ticks = extras().ticks(plan.player_id)
    items = [i.model_copy(update={"done": i.detector in ticks, "done_at": ticks.get(i.detector)}) for i in plan.items]
    return plan.model_copy(update={"items": items})


def _require_player(player_id: str) -> None:
    if not player_match_refs(player_id):
        raise HTTPException(status_code=404, detail="This player has no analysed matches yet.")


router = APIRouter(tags=["Coach"])


@router.post("/matches/{match_id}/players/{player_id}/ask", **media("text/event-stream", "Server-sent events: progress, then the answer."))
async def ask_coach(match_id: str, player_id: str, body: AskRequest, request: Request) -> StreamingResponse:
    """Ask tab over server-sent events.

    ``step`` events report each tool call while the coach looks things up;
    one ``answer`` event carries the verified answer (or the template
    fallback, ``source: "template"``). Unverified text is never streamed.
    """
    require_analysis(match_id, player_id)
    return _ask_stream(
        lambda on_step: pipeline_module.coach_jobs(repo).ask(match_id, player_id, body, on_step=on_step),
        f"{match_id} / {player_id}",
        job=AskJob("ask", current_user(request), match_id, player_id, body.question, body.language,
                   answer_evidence_version(match_id, player_id), body.round),
        request=request,
    )


@router.post("/players/{player_id}/ask", **media("text/event-stream", "Server-sent events: progress, then the answer."))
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
                   answer_evidence_version(None, player_id), citable=citable_versions(player_id)),
        request=request,
    )


@router.post("/coach/ask", **media("text/event-stream", "Server-sent events: progress, then the answer."))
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


@router.get("/players/{player_id}/plan", response_model=PracticePlan)
def get_plan(player_id: str, lang: CoachLanguage = "en") -> PracticePlan:
    """The stored plan, or a new one written now."""
    _require_player(player_id)
    stored = extras().plan(player_id, lang)
    if stored:
        return _with_ticks(PracticePlan.model_validate(stored))
    return new_plan(player_id, lang)


@router.post("/players/{player_id}/plan", response_model=PracticePlan, status_code=201)
def new_plan(player_id: str, lang: CoachLanguage = "en") -> PracticePlan:
    """Write a fresh plan from the matches analysed so far (after ticking drills off, say)."""
    _require_player(player_id)
    plan = run_sync(pipeline_module.coach_jobs(repo).practice_plan(player_id, lang))
    extras().save_plan(player_id, lang, plan.model_dump(by_alias=True))
    return plan


@router.get("/players/{player_id}/plan/history", response_model=list[PracticePlan])
def earlier_plans(player_id: str, lang: CoachLanguage = "en") -> list[PracticePlan]:
    """Plans written before the current one, newest first, as they were saved."""
    _require_player(player_id)
    return [PracticePlan.model_validate(p) for p in extras().earlier_plans(player_id, lang)]


@router.put("/players/{player_id}/plan/items/{detector}", response_model=PracticePlan)
def tick_plan_item(player_id: str, detector: str, body: PlanTickRequest, lang: CoachLanguage = "en") -> PracticePlan:
    stored = extras().plan(player_id, lang)
    if not stored or not any(i["detector"] == detector for i in stored["items"]):
        raise HTTPException(status_code=404, detail="That item is not in the plan.")
    extras().set_tick(player_id, detector, body.done)
    return _with_ticks(PracticePlan.model_validate(stored))


@router.get("/matches/{match_id}/asks", response_model=list[AskHistoryItem], response_model_exclude_unset=True)
def ask_history(match_id: str, user: dict = Depends(current_user)) -> list[dict[str, Any]]:
    match_record(match_id)
    player = repo.analysis.get_player(match_id)
    if not player:
        return []
    return users().asks(user["id"], match_id, limit=50, evidence_version=answer_evidence_version(match_id, player))


@router.get("/players/{player_id}/asks", response_model=list[AskHistoryItem])
def ask_history_across(player_id: str, user: dict = Depends(current_user)) -> list[dict[str, Any]]:
    # The evidence version hashes the M1, M2, … numbering, so a row shown here was saved under today's refs
    rows = [a for a in users().asks(user["id"], limit=200, evidence_version=answer_evidence_version(None, player_id))
            if a["matchId"] is None and a["playerId"] == player_id][:50]
    return [{**a, **cited_matches(player_id, a["citations"])} for a in rows]
