"""Bind saved and in-flight Ask answers to the evidence they can cite."""
import hashlib
import json

from app.coach.tools import player_match_refs
from app.repositories.matches import repo
from app.rag.index import default_index
from app.coach.prompts import load_prompt


def answer_evidence_version(match_id: str | None, player_id: str) -> str:
    if match_id is not None:
        values = [(match_id, repo.analysis.evidence_version(match_id, player_id))]
    else:
        refs = player_match_refs(player_id)
        values = [(ref, mid, repo.analysis.evidence_version(mid, player_id)) for ref, mid in refs.items()]
    # K-number citations can move when sources are edited or inserted. Hide old
    # answers after a corpus change, just as after a changed finding ID mapping.
    values.append(('knowledge', default_index().evidence_version()))
    values.append(('answer-policy-v2', load_prompt('answer_question').version, load_prompt('answer_across').version))
    return hashlib.sha256(json.dumps(values).encode()).hexdigest()


def citable_versions(player_id: str) -> dict[str, object]:
    """What a Coach page citation depends on: each match ref ("M2") with its match id and evidence version,
    and "K" for the knowledge cards, so an answer can be re-checked against only what it cites."""
    out: dict[str, object] = {ref: (mid, repo.analysis.evidence_version(mid, player_id)) for ref, mid in player_match_refs(player_id).items()}
    out["K"] = default_index().evidence_version()
    return out


def cited_matches(player_id: str, citations: list[str]) -> dict:
    """For the [M2:F3] an answer cites: ``matches`` ("M2" -> match id) and ``citedFindings``
    ("M2:F3" -> map, round and when the match was added), so its chip can say which match and round."""
    from app.services.progress import added_when  # imported here: progress pulls in the coach review modules

    refs = player_match_refs(player_id)
    matches: dict[str, str] = {}
    cited: dict[str, dict] = {}
    for c in citations:
        ref, _, fid = c.partition(":")
        if not fid.startswith("F") or ref not in refs:
            continue
        matches[ref] = refs[ref]
        finding = next((f for f in repo.analysis.findings(refs[ref], player_id) if f.id == fid), None)
        if finding:
            record = repo.get(refs[ref]) or {}
            cited[c] = {"map": (record.get("match") or {}).get("map"), "round": finding.round, "when": added_when(record)}
    return {"matches": dict(sorted(matches.items())), "citedFindings": cited}
