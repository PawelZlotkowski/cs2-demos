"""Helpers several route modules share."""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from app.core.config import settings
from app.models.contracts import REPLAY_READY_STATUSES
from app.repositories.matches import repo


def replay_ready(record: dict) -> bool:
    return bool(record.get("is_sample")) or record["status"] in REPLAY_READY_STATUSES


def require_analysis(match_id: str, player_id: str) -> None:
    if not repo.get(match_id):
        raise HTTPException(status_code=404, detail="Match not found.")
    if not repo.analysis.has_analysis(match_id, player_id):
        raise HTTPException(status_code=404, detail="No analysis for that player yet.")


def match_record(match_id: str) -> dict[str, Any]:
    record = repo.get(match_id)
    if not record:
        raise HTTPException(status_code=404, detail="Match not found.")
    return record


def shares_on() -> None:
    if not settings.share_links:
        raise HTTPException(status_code=404, detail="Share links are off.")


def require_lab() -> None:
    if not settings.lab_enabled:
        raise HTTPException(status_code=404, detail="The Lab is off. Set RR_LAB_ENABLED=true and restart the API.")
