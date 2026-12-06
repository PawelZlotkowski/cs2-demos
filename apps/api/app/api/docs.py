"""What /docs shows: groups, error shapes and responses that are not JSON.

Each router in ``app/api/v1`` carries one of these tags (docs/planning/API-AUDIT-PLAN-2026-12-01.md).
"""

from __future__ import annotations

from typing import Any

from fastapi.responses import Response
from pydantic import BaseModel

# Docs order; one tag per router
TAGS: list[dict[str, str]] = [
    {"name": "System", "description": "Health, feature switches and server status. `/`, `/health` and `/features` need no sign-in."},
    {"name": "Auth", "description": "Sign-up, sign-in, sign-out, password reset and Steam sign-in. No sign-in needed."},
    {"name": "Account", "description": "The signed-in user: profile, settings, sessions, Steam link, data export and deletion."},
    {"name": "Matches", "description": "Upload, list, rename and delete matches; processing status, player choice, reruns, versions, sharing, feedback, progress and bookmarks."},
    {"name": "Replay", "description": "Rounds, the per-round radar replay and the event timeline."},
    {"name": "Clips", "description": "Round gameplay clips and per-moment clips (MP4)."},
    {"name": "Analysis", "description": "Detector findings, round stats and the moments picked for one player."},
    {"name": "Review", "description": "Coach text for moments, rounds and bookmarks, and the review summary and wrap-up."},
    {"name": "Coach", "description": "Ask the coach (server-sent events), ask history and practice plans."},
    {"name": "Players", "description": "Coached players and their progress across matches."},
    {"name": "Knowledge", "description": "Knowledge passages, notes, flags and map zones."},
    {"name": "Sharing", "description": "Read-only shared reviews, reached by link token without sign-in."},
    {"name": "Lab", "description": "Labelling, traces, evaluation and the training dataset. Admins and labellers."},
    {"name": "Admin", "description": "The admin panel. Admins only."},
]


class ErrorDetail(BaseModel):
    detail: str


# What ``guard`` can answer before any route runs
GUARD_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorDetail, "description": "Not signed in."},
    403: {"model": ErrorDetail, "description": "Missing role, a read-only token writing, or a write from another site."},
}

# Routes with a path parameter: it may not exist, or (for matches) not be yours
NOT_FOUND: dict[str, Any] = {"model": ErrorDetail, "description": "Not found, or not yours."}


def media(content_type: str, description: str) -> dict[str, Any]:
    """Route arguments for a body that is not JSON, so /docs shows its real type."""
    return {"response_class": Response, "responses": {200: {"content": {content_type: {}}, "description": description}}}
