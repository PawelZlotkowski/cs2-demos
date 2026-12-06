"""Real demo processing: decompress → parse → normalise → (player) → detect, plus optional video clips."""

from __future__ import annotations

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from pathlib import Path

from app.analysis.match_data import build_match_data
from app.analysis.run import analyse_player
from app.core.config import settings
from app.models.contracts import (
    REPLAY_READY_STATUSES,
    ClipStatus,
    MatchStatus,
    ProcessingStage,
    StatusResponse,
)
from app.processing.decompress import DecompressError, decompress_demo
from app.processing.normalize import normalize_parsed
from app.processing.parse_demo import ParseError, inspect_demo_roster, parse_demo_file
from app.processing.moment_clips import list_moment_clips, moment_recorder, queue_moment_clips
from app.processing.video_clips import get_or_init_manifest, load_manifest, video_worker
from app.repositories.matches import STAGE_LABELS, MatchRepository, repo

logger = logging.getLogger(__name__)

REPLAY_PIPELINE: list[MatchStatus] = [
    MatchStatus.uploaded,
    MatchStatus.decompressing,
    MatchStatus.decompressed,
    MatchStatus.inspecting,
    MatchStatus.awaiting_setup,
    MatchStatus.ready_to_parse,
    MatchStatus.parsing,
    MatchStatus.normalizing,
    MatchStatus.awaiting_player,
    MatchStatus.detecting,
    MatchStatus.selecting,
    MatchStatus.explaining,
    MatchStatus.recording,
    MatchStatus.complete,
]

# Stages shown on the processing page, in order
# (decompressing and decompressed read as one "Unpack demo" line, so only the first is listed)
VISIBLE_STAGES = [
    MatchStatus.decompressing,
    MatchStatus.parsing,
    MatchStatus.normalizing,
    MatchStatus.awaiting_player,
    MatchStatus.detecting,
]
# Shown only when the coach model is on (RR_LLM_ENABLED)
COACH_STAGES = [MatchStatus.selecting, MatchStatus.explaining]
# Shown when gameplay recording is on; asynchronous after explanations.
RECORD_STAGE = MatchStatus.recording
# "6 moments picked by ...", per the selection outcome's reason
PICKED_BY = {
    "agent": "the coach",
    "repaired": "the coach, adjusted to the clip rules",
    "rules": "code: the coach's picks broke the clip rules",
    "unavailable": "code: the coach model was unavailable",
}


class PlayerSelectionError(Exception):
    """User-facing reason a player cannot be analysed (status code attached)."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code

from app.services.gpu import gpu  # noqa: E402

_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="demo-parse")


class ProcessingPipeline:
    def __init__(self, repository: MatchRepository | None = None) -> None:
        self.repo = repository or repo
        self._lock = threading.RLock()
        self._running: set[str] = set()

    def enqueue(self, match_id: str) -> None:
        with self._lock:
            if match_id in self._running:
                return
            self._running.add(match_id)
        _executor.submit(self._run_safe, match_id)

    def _run_safe(self, match_id: str) -> None:
        try:
            self.process(match_id)
        except (KeyboardInterrupt, SystemExit):
            raise
        except BaseException:  # anything else must still end in `failed`, or the match is stuck mid-stage
            logger.exception("Unhandled processing error for %s", match_id)
            self.repo.set_status(match_id, MatchStatus.failed, error="Processing failed unexpectedly.")
        finally:
            with self._lock:
                self._running.discard(match_id)
            # Start may arrive just as the roster job is finishing. Do not lose it.
            if (self.repo.get(match_id) or {}).get("status") == MatchStatus.ready_to_parse:
                self.enqueue(match_id)

    def process(self, match_id: str) -> None:
        record = self.repo.get(match_id)
        if not record or record.get("is_sample"):
            return
        if record["status"] not in (
            MatchStatus.uploaded,
            MatchStatus.decompressing,
            MatchStatus.decompressed,
            MatchStatus.parsing,
            MatchStatus.normalizing,
            MatchStatus.ready_to_parse,
        ):
            return

        upload_path = Path(record["path"])
        work_dem = settings.resolved_work_dir() / f"{match_id}.dem"
        perf: dict[str, float | int] = {
            "uploadBytes": upload_path.stat().st_size if upload_path.exists() else 0,
        }

        try:
            prepared = record["status"] == MatchStatus.ready_to_parse and work_dem.exists()
            if not prepared:
                self.repo.set_status(match_id, MatchStatus.decompressing)
            t0 = time.perf_counter()
            if prepared:
                written = work_dem.stat().st_size
            else:
                written = decompress_demo(
                    upload_path,
                    work_dem,
                    max_output_bytes=settings.max_decompress_bytes,
                )
            perf["decompressSeconds"] = round(time.perf_counter() - t0, 3)
            perf["decompressedBytes"] = written
            if not prepared:
                self.repo.set_status(match_id, MatchStatus.decompressed)

            if record.get("requires_setup") and not self.repo.review_options(match_id):
                self.repo.set_status(match_id, MatchStatus.inspecting)
                map_name, players = inspect_demo_roster(str(work_dem))
                self.repo.persist_setup(match_id, map_name, players)
                return

            self.repo.set_status(match_id, MatchStatus.parsing)
            t1 = time.perf_counter()
            # Local pool avoids deadlock with the outer processing executor
            with ThreadPoolExecutor(max_workers=1) as parse_pool:
                future = parse_pool.submit(parse_demo_file, str(work_dem))
                try:
                    parsed = future.result(timeout=settings.parse_timeout_seconds)
                except FuturesTimeout as exc:
                    raise ParseError("Parsing timed out. Try a shorter demo.") from exc
            perf["parseSeconds"] = round(time.perf_counter() - t1, 3)

            self.repo.set_status(match_id, MatchStatus.normalizing)
            t2 = time.perf_counter()
            normalised = normalize_parsed(match_id, parsed)
            perf["normalizeSeconds"] = round(time.perf_counter() - t2, 3)
            normalised["perf"] = {**normalised.get("perf", {}), **perf}

            self.repo.persist_replay(match_id, normalised)
            options = self.repo.review_options(match_id)
            if options:
                if options["playerId"] not in {p["id"] for p in normalised["match"].get("players") or []}:
                    raise ParseError("The selected player is missing from the parsed roster. Try another recording.")
                self.repo.set_selected_player(match_id, options["playerId"])
                self.repo.set_status(match_id, MatchStatus.detecting)
                video_worker.enqueue(match_id)
                self._analyse_safe(match_id, options["playerId"], options["language"])
            else:
                # Older uploads still offer a player picker once the radar is ready.
                self.repo.set_status(match_id, MatchStatus.awaiting_player)
                video_worker.enqueue(match_id)
                self._auto_pick(match_id)
        except (DecompressError, ParseError) as exc:
            logger.warning("Processing failed for %s: %s", match_id, exc)
            self.repo.set_status(match_id, MatchStatus.failed, error=str(exc))
        except Exception as exc:
            logger.exception("Processing failed for %s", match_id)
            self.repo.set_status(
                match_id,
                MatchStatus.failed,
                error="Could not process that demo. Check the server log for details.",
            )
            raise exc

    def retry(self, match_id: str) -> None:
        """Run a failed match again from its stored upload. A confirmed player, focus and language are kept."""
        with self._lock:
            record = self.repo.get(match_id)
            if not record or record.get("is_sample"):
                raise PlayerSelectionError("Match not found.", 404)
            if record["status"] != MatchStatus.failed:
                raise PlayerSelectionError("Only a match whose processing failed can be retried.", 409)
            if not record.get("path") or not Path(record["path"]).is_file():
                raise PlayerSelectionError(
                    "The uploaded demo is no longer on the server. Upload the demo again to review it.", 410
                )
            # The unpacked demo may be partial or the cause of the failure, so the retry unpacks it again.
            (settings.resolved_work_dir() / f"{match_id}.dem").unlink(missing_ok=True)
            logger.info("Retrying %s after: %s", match_id, record.get("error"))
            self.repo.set_status(match_id, MatchStatus.uploaded)
        self.enqueue(match_id)

    def _auto_pick(self, match_id: str) -> None:
        """A06: the owner's linked SteamID is in the demo, so coach them without asking."""
        if not settings.auth_enabled:
            return
        from app.auth.store import users

        try:
            store = users()
            owner = store.owner(match_id)
            steam_id = store.steam_id(owner) if owner else None
            record = self.repo.get(match_id) or {}
            roster = {p["id"] for p in (record.get("match") or {}).get("players") or []}
            if steam_id and steam_id in roster:
                language = store.user_settings(owner).get("language") or "en"
                logger.info("Auto-picked the signed-in player for %s", match_id)
                self.select_player(match_id, steam_id, language=language, run_async=False)
        except Exception:
            logger.exception("Auto-pick failed for %s; the player picker stays open", match_id)

    # --- coach analysis (AI Coach plan §3 steps 3–4) ---

    def select_player(
        self, match_id: str, player_id: str, *, language: str = "en", focus: str = "overall", run_async: bool = True
    ) -> None:
        with self._lock:
            self._select_player(match_id, player_id, language=language, focus=focus, run_async=run_async)

    def _select_player(
        self, match_id: str, player_id: str, *, language: str = "en", focus: str = "overall", run_async: bool = True
    ) -> None:
        """Store the chosen player and run the detectors for them."""
        record = self.repo.get(match_id)
        if not record:
            raise PlayerSelectionError("Match not found.", 404)
        if focus not in ("overall", "shooting", "utility", "teamwork"):
            raise PlayerSelectionError("Unknown review focus.", 400)
        if record["status"] == MatchStatus.awaiting_setup:
            if player_id not in {p["id"] for p in record["match"].get("players") or []}:
                raise PlayerSelectionError("That player is not in this match.", 400)
            self.repo.set_review_options(match_id, player_id, focus, language)
            self.repo.set_selected_player(match_id, player_id)
            self.repo.set_status(match_id, MatchStatus.ready_to_parse)
            if run_async:
                self.enqueue(match_id)
            else:
                self.process(match_id)
            return
        if record.get("is_sample") or not self.repo.has_analysis_input(match_id):
            raise PlayerSelectionError(
                "This match was processed before the coach existed. Upload the demo again to analyse it.",
                409,
            )
        if record["status"] not in (MatchStatus.awaiting_player, MatchStatus.complete):
            raise PlayerSelectionError("Match is not ready for player selection yet.", 409)
        roster = {p["id"] for p in record["match"].get("players") or []}
        if player_id not in roster:
            raise PlayerSelectionError("That player is not in this match.", 400)

        self.repo.set_review_options(match_id, player_id, focus, language)
        self.repo.set_selected_player(match_id, player_id)
        self.repo.set_status(match_id, MatchStatus.detecting)
        if run_async:
            _executor.submit(self._analyse_safe, match_id, player_id, language)
        else:
            self._analyse_safe(match_id, player_id, language)

    def _analyse_safe(self, match_id: str, player_id: str, language: str = "en") -> None:
        from app.auth.scope import scope_for_match, visible_matches

        # The coach's history tools see only what the match's owner owns (A04)
        visible_matches.set(scope_for_match(match_id))
        try:
            t0 = time.perf_counter()
            analysis_json, replays = self.repo.load_analysis_input(match_id)
            match = build_match_data(analysis_json, replays)
            focus = self.repo.review_options(match_id).get("focus", "overall")
            result = analyse_player(match, player_id, focus=focus)
            self.repo.analysis.save(result)
            self.repo.refresh_score(match_id)
            logger.info(
                "Analysed %s for %s: %d findings, %d moments in %.2f s",
                match_id,
                player_id,
                len(result.findings),
                len(result.moments),
                time.perf_counter() - t0,
            )
        except Exception:
            logger.exception("Analysis failed for %s / %s", match_id, player_id)
            # Radar stays usable: go back to player selection with an honest error
            self.repo.set_status(
                match_id,
                MatchStatus.awaiting_player,
                error="Could not analyse that player. Check the server log for details.",
            )
            return
        if settings.llm_enabled:
            self._select_safe(match_id, player_id)
        if settings.llm_enabled:
            self._explain_safe(match_id, player_id, language)
        # Recording has its own status. A slow game launch must not hold the
        # evidence/review page hostage. Finish inference before starting capture.
        self._record_moments(match_id, player_id)
        self.repo.set_status(match_id, MatchStatus.complete)

    def _record_moments(self, match_id: str, player_id: str) -> None:
        """Queue optional clips; failures do not prevent opening the analysis."""
        try:
            queue_moment_clips(match_id, player_id, self.repo)
            if not settings.csdm_enabled:
                return
            moment_recorder.enqueue(match_id, player_id)
        except Exception:
            logger.exception("Recording moment clips failed for %s / %s", match_id, player_id)

    def _select_safe(self, match_id: str, player_id: str) -> None:
        """Moment selection by the coach (plan §3 step 5).

        The ranker's moments are already stored, so a failure here still leaves
        a complete analysis; the job traces record why.
        """
        from app.coach.jobs import run_sync

        record = self.repo.get(match_id) or {}
        record.pop("selection", None)
        try:
            self.repo.set_status(match_id, MatchStatus.selecting)
            t0 = time.perf_counter()
            with gpu.slot("select", match_id=match_id, player_id=player_id):
                outcome = run_sync(coach_jobs(self.repo).select_moments(match_id, player_id))
            record["selection"] = outcome.reason  # for the stage text: why these moments
            logger.info(
                "Moments for %s by %s in %.1f s", match_id, outcome.source, time.perf_counter() - t0
            )
        except Exception:
            logger.exception("Moment selection failed for %s / %s; keeping the ranker's moments", match_id, player_id)

    def _explain_safe(self, match_id: str, player_id: str, language: str) -> None:
        """Explanations of the moments (plan §3 step 7)."""
        from app.coach.jobs import run_sync

        try:
            self.repo.set_status(match_id, MatchStatus.explaining)
            t0 = time.perf_counter()
            with gpu.slot("explain", match_id=match_id, player_id=player_id):
                run_sync(coach_jobs(self.repo).explain_all_moments(match_id, player_id, language))
            logger.info("Explanations for %s in %.1f s", match_id, time.perf_counter() - t0)
        except Exception:
            logger.exception("Explanations failed for %s / %s", match_id, player_id)
        # The overview summary and the closing wrap-up (design plan items 2 and 3)
        for part in ("summary", "wrapup"):
            try:
                with gpu.slot("review", match_id=match_id, player_id=player_id):
                    run_sync(coach_jobs(self.repo).review(match_id, player_id, part, language))
            except Exception:
                logger.exception("Review %s failed for %s / %s", part, match_id, player_id)

    def _recording_progress(self, match_id: str, player_id: str, state: str) -> tuple[dict[str, int] | None, str]:
        clips = [c for c in list_moment_clips(match_id, player_id, self.repo) if c.moment_id]
        ready = sum(1 for c in clips if c.status == ClipStatus.ready)
        failed = sum(1 for c in clips if c.status == ClipStatus.failed)
        if state == "active":
            return {"done": ready + failed, "total": len(clips)}, "Recording the player's view of each moment in CS2"
        if not clips:
            return None, "No moments to record"
        detail = f"{ready} of {len(clips)} clips recorded"
        return None, detail + (f", {failed} failed" if failed else "")

    def _selection_detail(self, match_id: str, player_id: str) -> str:
        moments = self.repo.analysis.moments(match_id, player_id)
        # The selection's reason lives in memory; after a restart only the moments' source is known
        why = (self.repo.get(match_id) or {}).get("selection") or ("agent" if any(m.source == "agent" for m in moments) else "")
        return f"{len(moments)} moments picked by {PICKED_BY.get(why, 'code')}"

    def status_response(self, match_id: str) -> StatusResponse:
        record = self.repo.get(match_id)
        if not record:
            raise KeyError(match_id)
        # Kick processing if still uploaded
        if (
            not record.get("is_sample")
            and record["status"] in (MatchStatus.uploaded, MatchStatus.ready_to_parse)
        ):
            self.enqueue(match_id)
        status: MatchStatus = record["status"]
        clips = None
        if status in REPLAY_READY_STATUSES:
            clips = get_or_init_manifest(match_id, self.repo)
            if (
                settings.csdm_enabled
                and settings.csdm_round_clips
                and not record.get("is_sample")
                and clips
                and any(c.status == ClipStatus.queued for c in clips.clips)
            ):
                video_worker.enqueue(match_id)
                clips = load_manifest(match_id, self.repo) or clips
        else:
            clips = load_manifest(match_id, self.repo)
        return StatusResponse(
            id=match_id,
            status=status,
            stages=self._build_stages(record, status),
            error=record.get("error"),
            clips=clips,
        )

    def _build_stages(self, record: dict, current: MatchStatus) -> list[ProcessingStage]:
        if current == MatchStatus.failed:
            return [
                ProcessingStage(
                    id=MatchStatus.failed,
                    label=STAGE_LABELS[MatchStatus.failed],
                    state="error",
                    detail=record.get("error") or "Processing failed",
                )
            ]

        visible = list(VISIBLE_STAGES)
        if record.get("requires_setup"):
            visible = [MatchStatus.decompressing, MatchStatus.inspecting, MatchStatus.awaiting_setup, MatchStatus.parsing, MatchStatus.normalizing, MatchStatus.detecting]
        if settings.llm_enabled or current in COACH_STAGES:
            visible += COACH_STAGES
        if settings.csdm_enabled or current == RECORD_STAGE:
            # Capture starts after explanations and can finish after Studio opens.
            visible.append(RECORD_STAGE)
        if current == MatchStatus.complete and (
            record.get("is_sample") or not self.repo.has_analysis_input(record["id"])
        ):
            # Sample match, or parsed before the coach milestone: replay stages only
            visible = visible[:3]
        try:
            cur_idx = REPLAY_PIPELINE.index(current)
        except ValueError:
            cur_idx = 0

        stages: list[ProcessingStage] = []
        for st in visible:
            st_idx = REPLAY_PIPELINE.index(st)
            if current == MatchStatus.complete or cur_idx > st_idx:
                state = "done"
            elif cur_idx == st_idx:
                state = "active"
            else:
                state = "pending"
            detail = None
            if state == "done":
                if st == MatchStatus.parsing and record.get("match", {}).get("rounds"):
                    detail = f"{record['match']['rounds']} rounds"
                elif st == MatchStatus.normalizing and record.get("rounds"):
                    detail = f"{len(record['rounds'])} rounds normalised"
                elif st == MatchStatus.awaiting_player and record["match"].get("selectedPlayerId"):
                    detail = _player_name(record, record["match"]["selectedPlayerId"])
                elif st == MatchStatus.selecting and record["match"].get("selectedPlayerId"):
                    detail = self._selection_detail(record["id"], record["match"]["selectedPlayerId"])
                else:
                    detail = "Done"
            if state == "active" and st == MatchStatus.awaiting_player:
                detail = record.get("error") or "Radar is ready. Choose a player to analyse."
            if state == "active" and st == MatchStatus.awaiting_setup:
                detail = "Choose one player, a review focus and language. Full parsing starts only after confirmation."
            progress = None
            pid = record["match"].get("selectedPlayerId")
            if st == RECORD_STAGE and state != "pending" and pid:
                jobs = list_moment_clips(record["id"], pid, self.repo)
                if any(c.status in (ClipStatus.queued, ClipStatus.recording) for c in jobs):
                    state = "active"
                elif any(c.status == ClipStatus.failed for c in jobs):
                    state = "error"
                progress, detail = self._recording_progress(record["id"], pid, state)
            stages.append(
                ProcessingStage(
                    id=st,
                    label=STAGE_LABELS.get(st, st.value),
                    state=state,
                    detail=detail,
                    progress=progress,
                )
            )
        return stages


def coach_jobs(repository: MatchRepository):  # noqa: ANN201 - lazy import keeps the replay path light
    """The coach jobs for a repository (tests replace this)."""
    from app.coach.jobs import CoachJobs

    return CoachJobs(repository)


def _player_name(record: dict, player_id: str) -> str:
    for p in record["match"].get("players") or []:
        if p["id"] == player_id:
            return p["name"]
    return player_id


pipeline = ProcessingPipeline()
