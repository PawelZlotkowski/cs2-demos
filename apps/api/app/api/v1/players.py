"""Coached players and their progress across matches."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.contracts import CoachedPlayer, ProgressResponse
from app.repositories.matches import repo
from app.services import progress


router = APIRouter(tags=["Players"])


@router.get("/players/{player_id}/progress", response_model=ProgressResponse)
def player_progress(player_id: str) -> ProgressResponse:
    out = progress.progress(player_id)
    if out is None:
        raise HTTPException(status_code=404, detail="This player has no analysed matches yet.")
    return out


@router.get("/players", response_model=list[CoachedPlayer])
def coached_players() -> list[CoachedPlayer]:
    """Players picked for review, most analysed first, for the Coach page."""
    out = []
    for pid, match_ids in repo.analysis.coached_players():
        name, maps = pid, []
        for mid in match_ids:
            match = (repo.get(mid) or {}).get("match") or {}
            for p in match.get("players") or []:
                if p.get("id") == pid:
                    name = p.get("name") or name
            if match.get("map") and match["map"] not in maps:
                maps.append(match["map"])
        out.append(CoachedPlayer(id=pid, name=name, matches=len(match_ids), maps=maps))
    return sorted(out, key=lambda p: -p.matches)
