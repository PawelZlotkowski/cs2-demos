"""Health, feature switches and server status. `/features` needs no sign-in; `/` and `/health` sit outside the version, for probes."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings
from app.models.contracts import SystemStatus
from app.models.lab import AnalysisPolicy, Features
from app.services.system import system_status


router = APIRouter(tags=["System"])


@router.get("/analysis-policy", response_model=AnalysisPolicy)
def analysis_policy() -> dict:
    from app.analysis.policy import policy_description

    return policy_description(settings.analysis_profile)


@router.get("/system", response_model=SystemStatus)
async def get_system() -> SystemStatus:
    return await system_status()


@router.get("/features", response_model=Features)
def features() -> dict[str, bool]:
    """Switches the web app needs before it draws the nav."""
    return {
        "lab": settings.lab_enabled,
        "auth": settings.auth_enabled,
        "shareLinks": settings.share_links,
        "studyMode": settings.study_mode,
    }
