"""The signed-in user: profile, settings, sessions, Steam link, data export and deletion."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.auth.deps import current_user
from app.auth.store import users
from app.coach.evidence import answer_evidence_version, cited_matches
from app.models.account import MyAskItem, MyPlayer
from app.models.contracts import ProgressResponse
from app.repositories.matches import repo
from app.services import progress


def my_player_id(user: dict[str, Any]) -> str | None:
    """The linked SteamID when it has analysed matches, else the most coached player."""
    coached = repo.analysis.coached_players()  # already limited to the user's matches
    steam_id = users().steam_id(user["id"]) if user["id"] != "local" else None
    if steam_id and any(pid == steam_id for pid, _ in coached):
        return steam_id
    if not coached:
        return None
    return max(coached, key=lambda row: len(row[1]))[0]


router = APIRouter(tags=["Account"])


@router.get("/users/me/asks", response_model=list[MyAskItem], response_model_exclude_unset=True)
def my_asks(user: dict = Depends(current_user)) -> list[dict[str, Any]]:
    """Every saved question of the caller, newest first; ``current`` says whether its citations still hold."""
    rows = users().asks(user["id"], limit=300)[::-1]
    versions = {key: answer_evidence_version(*key) for key in {(a["matchId"], a["playerId"]) for a in rows}}
    records = {mid: repo.get(mid) for mid in {a["matchId"] for a in rows if a["matchId"]}}
    out = []
    for a in rows:
        record = records.get(a["matchId"]) if a["matchId"] else None
        row = {**a, "current": a["evidenceVersion"] == versions[(a["matchId"], a["playerId"])]}
        if a["matchId"]:
            row["matchExists"] = record is not None
            row["current"] = row["current"] and record is not None
            row["map"] = ((record or {}).get("match") or {}).get("map")
        elif row["current"]:
            row.update(cited_matches(a["playerId"], a["citations"]))
        out.append(row)
    return out


@router.get("/users/me/player", response_model=MyPlayer)
def me_player(user: dict = Depends(current_user)) -> dict[str, Any]:
    return {"playerId": my_player_id(user), "steamId": users().steam_id(user["id"]) if user["id"] != "local" else None}


@router.get("/users/me/progress", response_model=ProgressResponse)
def me_progress(user: dict = Depends(current_user)) -> ProgressResponse:
    from app.services import progress

    pid = my_player_id(user)
    result = progress.progress(pid) if pid else None
    if result is None:
        raise HTTPException(status_code=404, detail="No reviewed matches yet.")
    return result
