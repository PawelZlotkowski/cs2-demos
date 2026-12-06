"""Read-only shared reviews, reached by link token without sign-in."""

from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.api.docs import media
from app.api.v1.deps import shares_on
from app.auth.store import users
from app.models.account import SharedReview
from app.models.contracts import RoundReplay, RoundSummary
from app.processing.moment_clips import list_moment_clips, moment_clip_file
from app.repositories.matches import repo


def _shared(token: str) -> tuple[str, str]:
    shares_on()
    match_id = users().shared_match(token)
    player_id = repo.analysis.get_player(match_id) if match_id else None
    if not match_id or not repo.get(match_id) or not player_id:
        raise HTTPException(status_code=404, detail="That link does not work any more.")
    return match_id, player_id


_STEAM_ID = re.compile(r"7656119\d{10}")


def _masked(match_id: str, data: Any) -> Any:
    """The same data with every SteamID swapped for a per-match alias (``p1``…), stable across calls.

    A shared link shows names only. Aliases follow the match roster's order, so the replay,
    findings and round stats still refer to one another; an id outside the roster becomes
    ``unknown`` rather than leaking.
    """
    roster = ((repo.get(match_id) or {}).get("match") or {}).get("players") or []
    alias = {p["id"]: f"p{i + 1}" for i, p in enumerate(roster) if p.get("id")}
    # Event ids can arrive float-rounded from the parser (as makeRosterLookup notes on the web)
    near = {float(k): a for k, a in alias.items() if _STEAM_ID.fullmatch(k)}

    def swap(m: re.Match[str]) -> str:
        return alias.get(m[0]) or near.get(float(m[0]), "unknown")

    def walk(v: Any) -> Any:
        if isinstance(v, dict):
            return {k: walk(x) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, str):
            # Inside text too: a player missing from the analysis roster is named by SteamID in finding summaries
            return alias[v] if v in alias else _STEAM_ID.sub(swap, v)
        return v

    return walk(data)


router = APIRouter(tags=["Sharing"])


@router.get("/shared/{token}", response_model=SharedReview, response_model_exclude_unset=True)
def shared_review(token: str) -> dict[str, Any]:
    """The coached player's moments, findings, round stats, clips and explanations; names only, no SteamIDs, no Ask."""
    from app.processing.moment_clips import list_moment_clips

    match_id, player_id = _shared(token)
    match = (repo.get(match_id) or {}).get("match") or {}
    player = next((p for p in match.get("players") or [] if p.get("id") == player_id), {})
    moments = repo.analysis.moments(match_id, player_id)
    # The review only (doc 27 §8): the owner's own round and bookmark-window explanations stay private
    shown = {m.id for m in moments} | {"summary", "wrapup"}
    explanations = [e for e in repo.analysis.explanations(match_id, player_id) if e.target in shown]
    langs = [e.lang for e in explanations]
    lang = max(set(langs), key=langs.count) if langs else "en"
    clips = {
        c.moment_id: {"clip": f"/shared/{token}/clips/{c.id}.mp4", "clipT0": c.t0, "clipT1": c.t1}
        for c in list_moment_clips(match_id, player_id)
        if c.status == "ready" and c.moment_id
    }
    return _masked(match_id, {
        "map": match.get("map"),
        "score": match.get("score"),
        "rounds": match.get("rounds"),
        "playerId": player_id,
        "playerName": player.get("name"),
        "lang": lang,
        "moments": [
            {**m.model_dump(by_alias=True, include={"id", "round", "t0", "t1", "kind", "picked_because", "finding_ids", "source"}), **clips.get(m.id, {"clip": None})}
            for m in moments
        ],
        "findings": [f.model_dump(by_alias=True) for f in repo.analysis.findings(match_id, player_id)],
        "roundStats": [s.model_dump(by_alias=True) for s in repo.analysis.round_stats(match_id, player_id)],
        "explanations": {e.target: e.text for e in explanations if e.lang == lang},
    })


@router.get("/shared/{token}/rounds", response_model=list[RoundSummary])
def shared_rounds(token: str) -> list[dict[str, Any]]:
    from app.api.v1.replay import list_rounds

    match_id, _ = _shared(token)
    return _masked(match_id, [r.model_copy(update={"clip": None}).model_dump(by_alias=True) for r in list_rounds(match_id)])


@router.get("/shared/{token}/rounds/{round_id}/replay", response_model=RoundReplay)
def shared_round_replay(token: str, round_id: str) -> dict[str, Any]:
    from app.api.v1.replay import get_round_replay

    match_id, _ = _shared(token)
    replay = get_round_replay(match_id, round_id).model_copy(update={"clip": None, "match_id": "shared"})
    return _masked(match_id, replay.model_dump(by_alias=True))


@router.get("/shared/{token}/clips/{clip_id}.mp4", **media("video/mp4", "The clip."))
def shared_clip(token: str, clip_id: str) -> FileResponse:
    from app.processing.moment_clips import list_moment_clips, moment_clip_file

    match_id, player_id = _shared(token)
    clip = next((c for c in list_moment_clips(match_id, player_id) if c.id == clip_id and c.moment_id), None)
    if clip is None or clip.status != "ready":
        raise HTTPException(status_code=404, detail="Clip not found.")
    return FileResponse(moment_clip_file(match_id, clip_id), media_type="video/mp4", headers={"Cache-Control": "private, max-age=600"})
