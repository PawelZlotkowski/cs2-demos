"""Coach tools (AI Coach plan §5), defined once for every adapter.

Each tool is a plain function with typed keyword arguments and a docstring
written for the model. The MCP server (``coach/mcp_server.py``, run from
``apps/mcp/``) and the in-process adapter (``coach/backends.py``) both read
the same signature, so the schema the model sees cannot drift.

Results are compact JSON dicts: short keys, rounded numbers, callouts instead
of coordinates, names instead of SteamIDs where the model has to talk about
people. The local model runs with a 16k context, so every result stays small
(sizes are logged per call). A tool that cannot answer returns ``{"error": ...}``
rather than raising, so the model can correct its arguments.

``search_knowledge`` reads the RAG index (``app/rag``). ``request_clip`` queues a
job for the CS Demo Manager recorder (``app/processing/moment_clips.py``).
"""

from __future__ import annotations

import functools
import inspect
import json
import logging
import statistics
import threading
from collections import OrderedDict
from collections.abc import Callable
from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field

from app.auth.scope import allowed, can_write
from app.analysis.detectors import DETECTORS
from app.analysis.detectors.economy_mismatch import TEAM_BUY_EQUIP, TEAM_SAVE_EQUIP, is_pistol_round
from app.analysis.match_data import MatchData, RoundData, build_match_data
from app.maps.zones import zone_at
from app.analysis.ranker import MIN_EACH, MIN_GAP_S, MIN_MOMENTS, TARGET
from app.models.contracts import Finding, RoundStats, SelectedMoment

logger = logging.getLogger(__name__)

MatchId = Annotated[str, Field(description="Match id from the context line.")]
PlayerId = Annotated[str, Field(description="SteamID64 of the coached player, from the context line.")]
RoundNo = Annotated[int, Field(ge=1, description="Round number, 1-based.")]

# Hard caps that keep results inside the context budget
MAX_FINDINGS = 40
MAX_TIMELINE_EVENTS = 60


class ToolError(ValueError):
    """The model asked for something that does not exist; shown to the model."""


# --- data access -----------------------------------------------------------


class _Data:
    """Repository access plus a small cache of built ``MatchData``."""

    def __init__(self) -> None:
        self._repo: Any = None
        self._cache: OrderedDict[str, MatchData] = OrderedDict()
        self._lock = threading.Lock()

    @property
    def repo(self) -> Any:
        if self._repo is None:
            from app.repositories.matches import repo

            self._repo = repo
        return self._repo

    def use(self, repository: Any) -> None:
        with self._lock:
            self._repo = repository
            self._cache.clear()

    def match(self, match_id: str) -> MatchData:
        if not allowed(match_id):
            raise ToolError(f"Unknown match_id {match_id!r}.")
        if not self.repo.get(match_id):
            # Deleted since it was cached: never serve it again
            with self._lock:
                self._cache.pop(match_id, None)
            raise ToolError(f"Unknown match_id {match_id!r}.")
        with self._lock:
            if match_id in self._cache:
                self._cache.move_to_end(match_id)
                return self._cache[match_id]
        if not self.repo.has_analysis_input(match_id):
            raise ToolError("This match has no analysis data. It was parsed before the coach existed.")
        analysis, replays = self.repo.load_analysis_input(match_id)
        data = build_match_data(analysis, replays)
        with self._lock:
            self._cache[match_id] = data
            while len(self._cache) > 4:
                self._cache.popitem(last=False)
        return data

    def findings(self, match_id: str, player_id: str, **filters: Any) -> list[Finding]:
        if not allowed(match_id):
            raise ToolError(f"Unknown match_id {match_id!r}.")
        if not self.repo.analysis.has_analysis(match_id, player_id):
            raise ToolError("No analysis for that player in this match.")
        return self.repo.analysis.findings(match_id, player_id, **filters)

    def stats(self, match_id: str, player_id: str) -> list[RoundStats]:
        if not allowed(match_id):
            raise ToolError(f"Unknown match_id {match_id!r}.")
        return self.repo.analysis.round_stats(match_id, player_id)


data = _Data()


def _check_write() -> None:
    if not can_write.get():
        raise ToolError("This app's token can only read. Ask the admin for a token that can write.")


def use_repository(repository: Any) -> None:
    """Point the tools at another repository (tests, eval runs)."""
    data.use(repository)


# --- registry --------------------------------------------------------------

ToolFn = Callable[..., dict[str, Any]]
TOOLS: dict[str, ToolFn] = {}


def tool(fn: ToolFn) -> ToolFn:
    """Register a tool; turn ``ToolError`` into an ``{"error": ...}`` result and log sizes."""

    @functools.wraps(fn)
    def wrapper(**kwargs: Any) -> dict[str, Any]:
        try:
            result = fn(**kwargs)
        except ToolError as exc:
            result = {"error": str(exc)}
        logger.info("tool %s -> %d bytes", fn.__name__, len(to_json(result)))
        return result

    TOOLS[fn.__name__] = wrapper
    return wrapper


def to_json(result: Any) -> str:
    return json.dumps(result, separators=(",", ":"), ensure_ascii=False)


# --- helpers ---------------------------------------------------------------


def _round(match: MatchData, round_no: int) -> RoundData:
    rd = match.round(round_no)
    if rd is None or rd.is_knife:
        playable = [r.number for r in match.playable_rounds()]
        raise ToolError(f"No round {round_no}. Rounds are {playable[0]}-{playable[-1]}." if playable else "No rounds.")
    return rd


def _zone(match: MatchData, pos: tuple[float, ...] | None) -> str | None:
    return zone_at(match.map_name, pos[0], pos[1]) if pos else None


def _finding_row(f: Finding) -> dict[str, Any]:
    return {
        "id": f.id,
        "kind": f.kind,
        "detector": f.detector,
        "round": f.round,
        "t": round(f.t, 1),
        "zone": f.zone,
        "severity": round(f.severity, 2),
        "summary": f.summary,
    }


def _weapon(name: str) -> str:
    return name.removeprefix("weapon_") if name else name


# --- tools -----------------------------------------------------------------


@tool
def list_rounds(match_id: MatchId, player_id: PlayerId) -> dict[str, Any]:
    """List every round of the match for the coached player: side, whether the player's
    team won, the score after the round (player's team first), and the player's kills,
    deaths and damage. Use it to get an overview before looking at single rounds."""
    match = data.match(match_id)
    stats = {s.round: s for s in data.repo.analysis.round_stats(match_id, player_id)}
    own = opp = 0
    rows = []
    for rd in match.playable_rounds():
        side = rd.sides.get(player_id)
        if side is None:
            continue
        won = rd.winner == side if rd.winner else None
        if won is True:
            own += 1
        elif won is False:
            opp += 1
        s = stats.get(rd.number)
        rows.append(
            {
                "round": rd.number,
                "side": side,
                "won": won,
                "score": f"{own}-{opp}",
                "k": s.kills if s else None,
                "d": s.deaths if s else None,
                "dmg": s.damage if s else None,
            }
        )
    return {"map": match.map_name, "rounds": rows}


@tool
def get_round_stats(match_id: MatchId, player_id: PlayerId, round: RoundNo) -> dict[str, Any]:
    """Numbers for the coached player in one round (kills, deaths, damage, utility thrown,
    flashes, money, trades, time alive). Every number here may be quoted when you cite a
    finding from the same round."""
    stats = next((s for s in data.stats(match_id, player_id) if s.round == round), None)
    if stats is None:
        raise ToolError(f"No stats for round {round}.")
    return stats.model_dump(by_alias=True, exclude={"player_id"}, exclude_none=True)


@tool
def get_match_totals(match_id: MatchId, player_id: PlayerId) -> dict[str, Any]:
    """Whole-match totals for the coached player over the counted rounds: rounds played and
    won, kills, deaths, assists, damage, damage per round (ADR), headshot kills, utility
    thrown, opening kills and deaths, trade kills. Use it for questions about the whole match.
    These numbers may be quoted without citing a finding."""
    stats = data.stats(match_id, player_id)
    if not stats:
        raise ToolError("No round stats for this player.")
    total = lambda attr: sum(getattr(s, attr) for s in stats)
    rounds = len(stats)
    return {
        "matchTotals": {
            "rounds": rounds,
            "roundsWon": sum(1 for s in stats if s.won),
            "kills": total("kills"),
            "deaths": total("deaths"),
            "assists": total("assists"),
            "damage": total("damage"),
            "adr": round(total("damage") / rounds, 1),
            "headshotKills": total("headshot_kills"),
            "utilityThrown": total("utility_thrown"),
            "openingKills": sum(1 for s in stats if s.opening_kill),
            "openingDeaths": sum(1 for s in stats if s.opening_death),
            "tradeKills": total("trade_kills"),
        }
    }


@tool
def list_findings(
    match_id: MatchId,
    player_id: PlayerId,
    round: Annotated[int | None, Field(description="Only this round.")] = None,
    kind: Annotated[
        Literal["mistake", "good", "context", "pattern"] | None, Field(description="Only this kind.")
    ] = None,
    detector: Annotated[str | None, Field(description="Only this detector, e.g. untraded_death.")] = None,
) -> dict[str, Any]:
    """Findings the detectors produced for the coached player: id, kind, detector, round,
    round clock time t (s), callout zone, severity 0-1 and a one-line summary. Filter by
    round, kind or detector. Cite findings as [F12]. Use get_finding for the evidence."""
    if detector is not None and detector not in DETECTORS:
        raise ToolError(f"Unknown detector {detector!r}. Known: {', '.join(DETECTORS)}.")
    rows = data.findings(match_id, player_id, round_no=round, kind=kind, detector=detector)
    rows = sorted(rows, key=lambda f: -f.severity)[:MAX_FINDINGS] if len(rows) > MAX_FINDINGS else rows
    return {"count": len(rows), "findings": [_finding_row(f) for f in rows]}


@tool
def get_finding(
    match_id: MatchId,
    player_id: PlayerId,
    finding_id: Annotated[str, Field(pattern=r"^F\d+$", description="Finding id, e.g. F12.")],
    round: Annotated[int | None, Field(description="Only a finding from this round.")] = None,
) -> dict[str, Any]:
    """One finding with its full evidence. The evidence holds every number you may quote
    about it (distances in m, times in s, speeds in u/s, money in $)."""
    # A round-bound Ask binds round, so another round's finding stays out of reach
    f = next((f for f in data.findings(match_id, player_id, round_no=round) if f.id == finding_id), None)
    if f is None:
        raise ToolError(f"No finding {finding_id} for this player" + (f" in round {round}." if round else "."))
    match = data.match(match_id)
    row = _finding_row(f)
    row["evidence"] = f.evidence
    row["others"] = [match.name(o) for o in f.other_ids]
    return row


@tool
def get_round_timeline(match_id: MatchId, round: RoundNo) -> dict[str, Any]:
    """What happened in a round, in order: kills (who, weapon, headshot, callout), grenades
    thrown (type, thrower, callout) and bomb plant/defuse, each with its round clock time t
    in seconds, plus each side's buy (pistol round, eco, force or half buy, full buy).
    Names are player names. Cite times as [t:34.5]."""
    match = data.match(match_id)
    rd = _round(match, round)
    buy: Any = "pistol round"
    if not is_pistol_round(match, round):
        medians = {s: statistics.median(e.equip_value for p, e in rd.economy.items() if rd.sides.get(p) == s)
                   for s in ("CT", "T") if any(rd.sides.get(p) == s for p in rd.economy)}
        buy = {s: "full buy" if m >= TEAM_BUY_EQUIP else "eco" if m <= TEAM_SAVE_EQUIP else "force or half buy"
               for s, m in medians.items()}
    events: list[dict[str, Any]] = []
    for k in rd.kills:
        events.append(
            {
                "t": round_t(k.t),
                "e": "kill",
                "by": match.name(k.attacker),
                "on": match.name(k.victim),
                "w": _weapon(k.weapon),
                "hs": k.headshot or None,
                "at": _zone(match, k.victim_pos),
            }
        )
    for g in rd.grenades:
        events.append({"t": round_t(g.t), "e": g.type, "by": match.name(g.thrower), "at": _zone(match, g.pos)})
    for b in rd.bomb:
        if b.type in ("plant", "defuse"):
            events.append({"t": round_t(b.t), "e": b.type, "by": match.name(b.player), "at": _zone(match, b.pos)})
    events.sort(key=lambda e: e["t"])
    truncated = len(events) > MAX_TIMELINE_EVENTS
    events = [{k: v for k, v in e.items() if v is not None} for e in events[:MAX_TIMELINE_EVENTS]]
    out: dict[str, Any] = {
        "round": rd.number,
        "winner": rd.winner,
        "reason": rd.reason,
        "duration": round_t(rd.duration),
        "buy": buy,
        "events": events,
    }
    if truncated:
        out["truncated"] = True
    return out


@tool
def get_player_state(
    match_id: MatchId,
    round: RoundNo,
    t: Annotated[float, Field(ge=0, description="Round clock time in seconds.")],
) -> dict[str, Any]:
    """Every player at round clock time t: side, callout zone, health and whether alive.
    Positions come from 8 Hz samples, so t is rounded to the nearest earlier sample."""
    match = data.match(match_id)
    rd = _round(match, round)
    frame = rd.frame_at(t)
    if frame is None:
        raise ToolError("No position samples for this round.")
    # Kill events are the truth for deaths; samples can lag by one 8 Hz step
    alive_by_kills = rd.alive_at(t + 1e-6)
    players = []
    for pid, (x, y, _z, hp, sampled_alive) in sorted(
        frame.players.items(), key=lambda kv: (rd.sides.get(kv[0], ""), kv[0])
    ):
        alive = sampled_alive and pid in alive_by_kills
        players.append(
            {
                "name": match.name(pid),
                "side": rd.sides.get(pid),
                "zone": zone_at(match.map_name, x, y) if alive else None,
                "hp": hp if alive else 0,
                "alive": alive,
            }
        )
    return {"round": rd.number, "t": round_t(frame.t), "players": players}


@tool
def get_player_history(
    player_id: PlayerId,
    detector: Annotated[str | None, Field(description="Only this detector.")] = None,
    match_id: Annotated[str | None, Field(description="The current match, which is left out.")] = None,
) -> dict[str, Any]:
    """How often each detector fired for this player in their earlier analysed matches:
    findings per 10 rounds overall and per match, oldest match first. Use it to say whether
    a mistake is a habit. The current match is left out. Returns matches=0 when there is no history yet."""
    if detector is not None and detector not in DETECTORS:
        raise ToolError(f"Unknown detector {detector!r}. Known: {', '.join(DETECTORS)}.")
    history = data.repo.analysis.player_history(player_id, exclude_match_id=match_id)
    total_rounds = sum(h["rounds"] for h in history)
    detectors = [detector] if detector else sorted({d for h in history for d in h["counts"]})
    rates = {}
    for d in detectors:
        per_match = [h["counts"].get(d, 0) for h in history]
        count = sum(per_match)
        rates[d] = {
            "count": count,
            "per10Rounds": round(10 * count / total_rounds, 1) if total_rounds else None,
            "perMatch": per_match[-7:],
        }
    return {"matches": len(history), "rounds": total_rounds, "detectors": rates}


class MomentPick(BaseModel):
    """One picked moment, as the model writes it (camelCase like the contracts)."""

    round: int = Field(ge=1)
    t0: float = Field(ge=0, description="Window start, round clock seconds.")
    t1: float = Field(ge=0, description="Window end, round clock seconds.")
    findingIds: list[str] = Field(min_length=1, description="Cited findings, most important first.")
    kind: Literal["mistake", "good", "review"] = Field(
        description="review = worth a look: led by a context finding, only when the match lacks mistakes."
    )
    pickedBecause: str = Field(description="One sentence citing the lead finding, e.g. '[F12] ...'.")


@tool
def select_moments(
    match_id: MatchId,
    player_id: PlayerId,
    moments: Annotated[list[MomentPick], Field(description=f"Your {MIN_MOMENTS}-{TARGET} picks.")],
) -> dict[str, Any]:
    from app.coach.verify import verify_moments

    _check_write()
    findings = data.findings(match_id, player_id)
    result = verify_moments([m.model_dump() if isinstance(m, BaseModel) else m for m in moments], findings)
    if not result.ok:
        return {"ok": False, "errors": result.errors}
    stored = [m.model_copy(update={"source": "agent"}) for m in result.moments]
    data.repo.analysis.replace_moments(match_id, player_id, stored)
    return {"ok": True, "moments": [m.id for m in stored]}


# Built from the ranker's rules, which the checker applies too (a docstring cannot be an f-string)
select_moments.__doc__ = inspect.unwrap(select_moments).__doc__ = (
    f"""Validate and store your {MIN_MOMENTS}-{TARGET} picked moments for the player. Returns ok and the stored
    moment ids, or the list of problems to fix. Rules: every finding id exists, each window
    contains its findings and is at most 30 s long, at least {MIN_EACH} mistakes and {MIN_EACH} good plays when
    the match has them, no two moments within {MIN_GAP_S:.0f} s in the same round. Mistake slots the match cannot
    fill may go to review moments led by a context finding, never more than those empty slots."""
)


@tool
def search_knowledge(
    query: Annotated[str, Field(min_length=2, description="What to look up, in English, e.g. 'trading distance'.")],
    map: Annotated[
        Literal["de_ancient", "de_anubis", "de_mirage"] | None, Field(description="Also search this map's notes.")
    ] = None,
    k: Annotated[int, Field(ge=1, le=6, description="How many passages.")] = 3,
    match_id: Annotated[str | None, Field(description="The current match; its map is searched when map is left out.")] = None,
    side: Annotated[Literal["T", "CT"] | None, Field(description="Prefer cards for this side.")] = None,
) -> dict[str, Any]:
    """Search the coaching knowledge base (fundamentals, economy, roles and map notes) for cards
    that explain why something is a mistake and what to do instead, or answer a how-to question
    such as how to entry, hold a site or buy after a lost pistol round. Cite a card as [K7]."""
    from app.rag.index import default_index
    from app.rag.ingest import shown_text

    if map is None and match_id:
        map = data.match(match_id).map_name or None  # type: ignore[assignment]
    passages = default_index().search(query, map_name=map, side=side, k=k)
    return {
        "passages": [
            # Whole cards (at most about 150 words): a cut card loses its last steps
            {"id": p.id, "title": p.title, "map": p.map, "side": p.side, "source": p.source, "text": shown_text(p.text)}
            for p in passages
        ]
    }


@tool
def request_clip(
    match_id: MatchId,
    player_id: PlayerId,
    round: RoundNo,
    t0: Annotated[float, Field(ge=0, description="Clip start, round clock seconds.")],
    t1: Annotated[float, Field(ge=0, description="Clip end, round clock seconds.")],
) -> dict[str, Any]:
    """Queue a gameplay clip of the coached player's view for a round window (at most 60 s).
    Returns the clip job id and status. The radar replay is available meanwhile."""
    _check_write()
    if t1 <= t0 or t1 - t0 > 60:
        raise ToolError("Use 0 <= t0 < t1 with a window of at most 60 s.")
    match = data.match(match_id)
    _round(match, round)
    from app.core.config import settings
    from app.processing.moment_clips import moment_recorder

    job = data.repo.analysis.queue_clip(match_id, player_id, round, round_t(t0), round_t(t1))
    if not settings.csdm_enabled:
        return {**job, "note": "Queued, but gameplay recording is off on this server; the radar replay shows the round."}
    moment_recorder.enqueue(match_id, player_id)
    return {**job, "note": "Queued for recording from the player's view. The radar replay is available meanwhile."}


# --- across matches (doc 29 R05) -----------------------------------------------

MapName = Literal["de_ancient", "de_anubis", "de_mirage"]


def _map_key(name: str | None) -> str:
    """'Mirage', 'de_mirage' and 'mirage' compare equal."""
    return (name or "").lower().removeprefix("de_")


def player_match_refs(player_id: str) -> dict[str, str]:
    """``M1``, ``M2``, … for the player's analysed matches, oldest first -> match id.

    Short refs keep cross-match citations like [M2:F3] easy for a 14B model to copy;
    the numbering covers every match, so it does not change with a map filter."""
    history = data.repo.analysis.player_history(player_id)
    return {f"M{i}": h["matchId"] for i, h in enumerate(history, start=1)}


def cross_match_findings(
    player_id: str,
    *,
    map: str | None = None,
    detector: str | None = None,
    kind: str | None = None,
    zone: str | None = None,
) -> list[tuple[str, dict[str, Any], Finding]]:
    """(ref, match record, finding with id ``M2:F3``) across the player's matches, newest match first."""
    out: list[tuple[str, dict[str, Any], Finding]] = []
    for ref, match_id in reversed(list(player_match_refs(player_id).items())):
        record = data.repo.get(match_id) or {}
        if map and _map_key((record.get("match") or {}).get("map")) != _map_key(map):
            continue
        for f in data.repo.analysis.findings(match_id, player_id, kind=kind, detector=detector):
            if zone and (f.zone or "").lower() != zone.lower():
                continue
            out.append((ref, record, f.model_copy(update={"id": f"{ref}:{f.id}"})))
    return out


@tool
def list_matches(
    player_id: PlayerId,
    map: Annotated[MapName | None, Field(description="Only matches on this map.")] = None,
) -> dict[str, Any]:
    """List the coached player's analysed matches, oldest first, each with a short ref (M1, M2, ...),
    the map, the date, the score, the rounds played and how many mistakes and good plays were found.
    Use the ref to read a match's findings with find_moments and cite them as [M2:F3]."""
    refs = player_match_refs(player_id)
    if not refs:
        raise ToolError("This player has no analysed matches yet.")
    rows = []
    for ref, match_id in refs.items():
        record = data.repo.get(match_id) or {}
        match = record.get("match") or {}
        if map and _map_key(match.get("map")) != _map_key(map):
            continue
        findings = data.repo.analysis.findings(match_id, player_id)
        rows.append(
            {
                "ref": ref,
                "map": match.get("map"),
                "when": match.get("when"),
                "score": match.get("score"),
                "rounds": len(data.repo.analysis.round_stats(match_id, player_id)),
                "mistakes": sum(1 for f in findings if f.kind == "mistake"),
                "goodPlays": sum(1 for f in findings if f.kind == "good"),
            }
        )
    return {"playerMatches": rows}


@tool
def find_moments(
    player_id: PlayerId,
    detector: Annotated[str | None, Field(description="Only this detector, e.g. dry_peek.")] = None,
    kind: Annotated[Literal["mistake", "good", "context", "pattern"] | None, Field(description="Only this kind.")] = None,
    zone: Annotated[str | None, Field(description="Only this callout, e.g. 'A ramp'.")] = None,
    map: Annotated[MapName | None, Field(description="Only matches on this map.")] = None,
    limit: Annotated[int, Field(ge=1, le=12, description="How many, newest match first.")] = 8,
) -> dict[str, Any]:
    """Find findings across all the coached player's matches, newest match first: id (cite it as
    written, e.g. [M2:F3]), match ref, map, round, time, zone, detector, kind, summary and evidence.
    Use it for questions about habits and for examples from other matches."""
    if detector is not None and detector not in DETECTORS:
        raise ToolError(f"Unknown detector {detector!r}. Known: {', '.join(DETECTORS)}.")
    found = cross_match_findings(player_id, map=map, detector=detector, kind=kind, zone=zone)
    return {
        "total": len(found),
        "moments": [
            {
                **_finding_row(f),
                "match": ref,
                "map": (record.get("match") or {}).get("map"),
                "evidence": f.evidence,
            }
            for ref, record, f in found[:limit]
        ],
    }


def round_t(t: float) -> float:
    return round(t, 1)


def match_overview(match_id: str) -> dict[str, Any]:
    """Resource ``match://{id}/overview``: map, players and rounds (not a tool)."""
    match = data.match(match_id)
    record = data.repo.get(match_id) or {}
    return {
        "id": match_id,
        "map": match.map_name,
        "score": (record.get("match") or {}).get("score"),
        "players": [{"id": pid, "name": name} for pid, name in match.players.items()],
        "rounds": len(match.playable_rounds()),
        "selectedPlayerId": data.repo.analysis.get_player(match_id),
        "reviewFocus": (record.get("match") or {}).get("reviewFocus", "overall"),
    }


def moments_for(match_id: str, player_id: str) -> list[SelectedMoment]:
    return data.repo.analysis.moments(match_id, player_id)
