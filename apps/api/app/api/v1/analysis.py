"""Detector findings, round stats and the moments picked for one player."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.api.v1.deps import match_record, require_analysis
from app.coach.tools import cross_match_findings, player_match_refs
from app.models.contracts import Finding, GoodExample, GoodExamples, RoundStats, SelectedMoment
from app.repositories.matches import repo


router = APIRouter(tags=["Analysis"])


@router.get("/matches/{match_id}/players/{player_id}/findings", response_model=list[Finding])
def list_findings(
    match_id: str,
    player_id: str,
    round_no: int | None = Query(None, alias="round"),
    kind: str | None = None,
    detector: str | None = None,
) -> list[Finding]:
    require_analysis(match_id, player_id)
    return repo.analysis.findings(match_id, player_id, round_no=round_no, kind=kind, detector=detector)


@router.get("/matches/{match_id}/players/{player_id}/round-stats", response_model=list[RoundStats])
def list_round_stats(match_id: str, player_id: str) -> list[RoundStats]:
    require_analysis(match_id, player_id)
    return repo.analysis.round_stats(match_id, player_id)


@router.get("/matches/{match_id}/players/{player_id}/moments", response_model=list[SelectedMoment])
def list_player_moments(match_id: str, player_id: str) -> list[SelectedMoment]:
    require_analysis(match_id, player_id)
    return repo.analysis.moments(match_id, player_id)


@router.get(
    "/matches/{match_id}/players/{player_id}/findings/{finding_id}/good-examples", response_model=GoodExamples
)
def done_well(match_id: str, player_id: str, finding_id: str, limit: int = Query(3, ge=1, le=10)) -> GoodExamples:
    """D10 good plays of the same player in the same zone of the same map, newest match first."""
    require_analysis(match_id, player_id)
    finding = next((f for f in repo.analysis.findings(match_id, player_id) if f.id == finding_id), None)
    if finding is None:
        raise HTTPException(status_code=404, detail="Finding not found.")
    if not finding.zone:
        return GoodExamples(zone=None, items=[])
    map_name = (match_record(match_id).get("match") or {}).get("map")
    refs = player_match_refs(player_id)
    found = []
    for ref, _record, f in cross_match_findings(player_id, map=map_name, kind="good", zone=finding.zone):
        mid, fid = refs[ref], f.id.split(":", 1)[1]
        if mid == match_id and f.round == finding.round:
            continue
        found.append((f.severity, GoodExample(
            id=f.id, match_id=mid, finding_id=fid, round=f.round, t=f.t, zone=f.zone, summary=f.summary,
            same_match=mid == match_id,
        )))
    # The best play first; equal ones keep cross_match_findings' newest-match-first order
    items = [g for _sev, g in sorted(found, key=lambda x: -x[0])]
    return GoodExamples(zone=finding.zone, items=items[:limit])
