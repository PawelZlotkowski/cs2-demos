"""Knowledge passages, notes, flags and map zones."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.api.v1.deps import require_lab
from app.auth.deps import require_admin
from app.coach.tools import _map_key
from app.models.contracts import KnowledgeFlagRequest, KnowledgeNoteRequest, KnowledgeRow, MapZone
from app.models.lab import KnowledgePassage
from app.repositories.extras import extras
from app.services import knowledge


router = APIRouter(tags=["Knowledge"])


@router.get("/knowledge/{passage_id}", response_model=KnowledgePassage)
def get_knowledge(passage_id: str) -> dict:
    """One knowledge passage, for [K..] citation tokens in the Studio."""
    from app.rag.index import default_index
    from app.rag.ingest import shown_text

    passage = default_index().get(passage_id)
    if passage is None:
        raise HTTPException(status_code=404, detail="Passage not found.")
    return {"id": passage.id, "title": passage.title, "map": passage.map, "source": passage.source, "text": shown_text(passage.text)}


@router.get("/knowledge", response_model=list[KnowledgeRow])
def browse_knowledge(
    map_name: str | None = Query(None, alias="map"), zone: str | None = None, q: str | None = None
) -> list[KnowledgeRow]:
    return knowledge.list_knowledge(map_name, zone, q)


@router.get("/maps/{map_name}/zones", response_model=list[MapZone])
def zones(map_name: str) -> list[MapZone]:
    from app.maps.metadata import get_map_meta

    key = f"de_{_map_key(map_name)}"
    found = knowledge.map_zones(key)
    # A supported map without a zones file yet has none to draw, which is not an error
    if not found and not get_map_meta(key):
        raise HTTPException(status_code=404, detail="No zones for that map.")
    return found


@router.post("/knowledge/notes", response_model=KnowledgeRow, status_code=201, dependencies=[Depends(require_admin)])
def add_knowledge_note(body: KnowledgeNoteRequest) -> KnowledgeRow:
    """Admin only (the Lab switch until accounts): adds a passage and re-indexes."""
    require_lab()
    return knowledge.add_note(body)


@router.post("/knowledge/{passage_id}/flags", status_code=204)
def flag_passage(passage_id: str, body: KnowledgeFlagRequest) -> Response:
    if not any(r.id == passage_id for r in knowledge.list_knowledge()):
        raise HTTPException(status_code=404, detail="Passage not found.")
    extras().flag_passage(passage_id, body.note.strip())
    return Response(status_code=204)
