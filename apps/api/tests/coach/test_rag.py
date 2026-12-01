"""T31–T32: knowledge ingest, hybrid index and the committed starter knowledge."""

from __future__ import annotations

import re
from pathlib import Path

from app.rag.index import KnowledgeIndex
from app.rag.ingest import KNOWLEDGE_DIR, load_passages

DOC = """---
map: de_ancient
side: T
topic: test
source: own notes
---

Intro text before the first heading is ignored.

## Palace exits

Leave Palace with a flash.

## Empty

## Window smoke

Smoke Window before crossing mid.
"""


def test_ingest_chunks_by_heading(tmp_path):
    (tmp_path / "a.md").write_text(DOC)
    (tmp_path / "README.md").write_text("## Not indexed\n\ntext")
    (tmp_path / "SOURCES.md").write_text("## Source catalogue\n\nNot coaching advice")
    passages = load_passages(tmp_path)
    assert [p.title for p in passages] == ["Palace exits", "Window smoke"]
    assert all(re.fullmatch(r"K\d+", p.id) for p in passages) and len({p.id for p in passages}) == 2
    assert passages[0].map == "de_ancient" and passages[0].side == "T" and passages[0].source == "own notes"


def test_ingest_reads_subfolders(tmp_path):
    (tmp_path / "de_ancient").mkdir()
    (tmp_path / "general").mkdir()
    (tmp_path / "de_ancient" / "palace.md").write_text(DOC)
    (tmp_path / "general" / "trading.md").write_text("---\nmap: all\n---\n\n## Trade spacing\n\nStay close enough to trade.\n")
    passages = load_passages(tmp_path)
    assert [(p.file, p.map) for p in passages] == [
        ("de_ancient/palace.md", "de_ancient"),
        ("de_ancient/palace.md", "de_ancient"),
        ("general/trading.md", "all"),
    ]


def test_passage_ids_survive_added_notes(tmp_path):
    """Audit 15: ids come from file and title, so a file sorted earlier does not renumber later passages."""
    (tmp_path / "b.md").write_text(DOC)
    before = {p.title: p.id for p in load_passages(tmp_path)}
    (tmp_path / "a.md").write_text("---\nmap: all\n---\n\n## Trade spacing\n\nStay close.\n\n## Palace exits\n\nSame title, other file.\n")
    after = load_passages(tmp_path)
    assert {p.title: p.id for p in after if p.file == "b.md"} == before
    assert len({p.id for p in after}) == len(after) == 4


def test_committed_knowledge_parses():
    passages = load_passages(KNOWLEDGE_DIR)
    assert len(passages) >= 15
    # de_ancient cards are being written; Mirage stays as legacy regression evidence
    assert {"all", "de_anubis"} <= {p.map for p in passages} <= {"all", "de_ancient", "de_anubis", "de_mirage"}
    assert all(p.text and p.source for p in passages)


def test_search_filters_by_map_and_rebuilds_on_change(tmp_path):
    kdir = tmp_path / "k"
    kdir.mkdir()
    (kdir / "a.md").write_text(DOC)
    (kdir / "b.md").write_text(DOC.replace("de_ancient", "de_anubis").replace("Palace exits", "Anubis palace"))
    index = KnowledgeIndex(tmp_path / "k.db", kdir)
    hits = index.search("palace flash", map_name="de_ancient")
    assert [p.title for p in hits] == ["Palace exits"]
    assert len(index.search("palace flash")) == 2

    (kdir / "a.md").write_text(DOC.replace("Leave Palace with a flash.", "Leave Palace with a flash and a smoke."))
    assert "smoke" in index.search("palace", map_name="de_ancient")[0].text
    first = load_passages(kdir)[0]
    assert index.get(first.id).title == "Palace exits" and index.get("K99") is None


def test_dense_ranking_is_fused_with_bm25(tmp_path):
    kdir = tmp_path / "k"
    kdir.mkdir()
    (kdir / "a.md").write_text(DOC)

    def embed(texts: list[str]) -> list[list[float]]:
        # "window" texts point one way, everything else the other
        return [[1.0, 0.0] if "window" in t.lower() or "fenêtre" in t.lower() else [0.0, 1.0] for t in texts]

    index = KnowledgeIndex(tmp_path / "k.db", kdir, embedder=embed)
    # No shared words with the passage, so only the dense side can find it
    assert index.search("fenêtre", k=1)[0].title == "Window smoke"


def test_site_letters_are_search_terms(tmp_path):
    """Audit 16: "A site retake" and "B site retake" must not return the same passages."""
    index = KnowledgeIndex(tmp_path / "k.db", KNOWLEDGE_DIR)
    a = [p.title for p in index.search("A site retake", map_name="de_anubis", k=2)]
    b = [p.title for p in index.search("B site retake", map_name="de_anubis", k=2)]
    assert "Retake A" in a and "Retake B" not in a, a
    assert "Retake B" in b and "Retake A" not in b, b


def test_empty_query(tmp_path):
    assert KnowledgeIndex(tmp_path / "k.db", Path(tmp_path)).search("?") == []


def test_context_notes_retrieve_for_english_and_polish_queries(tmp_path):
    index = KnowledgeIndex(tmp_path / "k.db", KNOWLEDGE_DIR)
    cases = {
        "brak trade kolega": "Nearby trade outcomes and missed opportunities",
        "strzelanie w ruchu pistolet": "Moving shots require an engagement and weapon context",
        "crouch crab walk": "Crouched movement is not running",
        "nearby trade opportunity": "Nearby trade outcomes and missed opportunities",
    }
    for query, title in cases.items():
        hits = index.search(query, map_name="de_ancient", k=3)
        assert hits[0].title == title
        assert all(p.map in {"all", "de_ancient"} for p in hits)
        assert all(p.file != "SOURCES.md" for p in hits)


def _cards(tmp_path: Path, files: dict[str, str]) -> KnowledgeIndex:
    kdir = tmp_path / "k"
    kdir.mkdir()
    for name, text in files.items():
        (kdir / name).write_text(text, encoding="utf-8")
    return KnowledgeIndex(tmp_path / "k.db", kdir)


def _card(map_name: str, side: str, sections: str) -> str:
    return f"---\nmap: {map_name}\nside: {side}\ntopic: test\nsource: own notes\n---\n\n{sections}"


GENERAL = _card(
    "all",
    "any",
    "## Communication\n\nSay how many enemies you saw and how much damage you did.\n\n"
    "## Entry fragging\n\nThe entry goes first with a flash and a trade partner behind.\n\n"
    "## Flashing well\n\nA flash that pops before the peek blinds the defender.\n",
)


def test_question_words_do_not_outrank_the_topic(tmp_path):
    index = _cards(tmp_path, {"general.md": GENERAL})
    assert index.search("how to entry on Ancient", k=1)[0].title == "Entry fragging"
    assert index.search("how?") == []


def test_title_outweighs_body(tmp_path):
    index = _cards(tmp_path, {"a.md": _card("de_anubis", "CT", (
        "## A anchor\n\nStay alive on the site, delay with utility and wait for the rotation from mid.\n\n"
        "## Default\n\nThe anchor hears the anchor call; anchor anchor.\n"
    ))})
    assert index.search("anchor", map_name="de_anubis", k=1)[0].title == "A anchor"


def test_keywords_are_searched_and_sources_are_not(tmp_path):
    from app.rag.ingest import shown_text

    index = _cards(tmp_path, {"a.md": _card("de_anubis", "CT", (
        "## A anchor\n\nZones: A site.\nKeywords: hold, defend, obrona, trzymać.\n"
        "Hold the site from cover.\nSources: https://example.com/ancient-guide, https://example.com/other\n"
    ))})
    assert [p.title for p in index.search("obrona", map_name="de_anubis")] == ["A anchor"]
    assert index.search("guide example", map_name="de_anubis") == []
    # A URL naming Ancient must not pull the card into an Ancient search
    assert index.search("ancient guide") == []
    text = shown_text(index.search("trzymać", map_name="de_anubis")[0].text)
    assert text.startswith("Zones: A site.") and "Keywords" not in text and "Sources" not in text and "https" not in text


def test_map_inference_and_delivery_default(tmp_path):
    from app.rag.index import infer_map

    assert infer_map("jak bronić A na Anubisie") == "de_anubis"
    assert infer_map("wejście na B na Ancienta") == "de_ancient"
    assert infer_map("Mirage window smoke") == "de_mirage"
    assert infer_map("how to hold A site") is None
    index = _cards(tmp_path, {
        "anubis.md": _card("de_anubis", "any", "## Water smoke\n\nSmoke the water.\n"),
        "ancient.md": _card("de_ancient", "any", "## Cave smoke\n\nSmoke the cave.\n"),
        "mirage.md": _card("de_mirage", "any", "## Window smoke\n\nSmoke the window.\n"),
    })
    assert {p.title for p in index.search("smoke")} == {"Water smoke", "Cave smoke"}
    assert [p.title for p in index.search("smoke on Anubis")] == ["Water smoke"]
    assert [p.title for p in index.search("smoke on Mirage")] == ["Window smoke"]
    assert [p.title for p in index.search("smoke", map_name="de_mirage")] == ["Window smoke"]


def test_side_filter_prefers_and_fills(tmp_path):
    index = _cards(tmp_path, {
        "ct.md": _card("de_anubis", "CT", "## A anchor\n\nPlay the A site from cover.\n"),
        "t.md": _card("de_anubis", "T", "## A execute\n\nTake the A site with smokes, A site A site.\n"),
    })
    assert [p.title for p in index.search("A site", map_name="de_anubis", side="CT", k=1)] == ["A anchor"]
    assert [p.title for p in index.search("A site", map_name="de_anubis", side="T", k=2)] == ["A execute", "A anchor"]
    # Inferred from "hold": CT first, the T card still returned
    assert [p.title for p in index.search("hold A site", map_name="de_anubis")] == ["A anchor", "A execute"]


def test_polish_aliases_with_inflection_and_no_diacritics(tmp_path):
    index = _cards(tmp_path, {
        "general.md": GENERAL,
        "ct.md": _card("de_anubis", "CT", "## A anchor\n\nHold the A site from cover.\n"),
    })
    assert index.search("jak rzucać fleszem", k=1)[0].title == "Flashing well"
    assert index.search("jak bronic A na Anubisie", k=1)[0].title == "A anchor"
    assert index.search("jak wejsc pierwszy", k=1)[0].title == "Entry fragging"


def test_old_call_signature(tmp_path):
    index = _cards(tmp_path, {"general.md": GENERAL})
    hits = index.search("entry", map_name="de_ancient", k=2)
    assert hits[0].title == "Entry fragging" and len(hits) <= 2


def test_named_map_prefers_its_cards_over_general(tmp_path):
    index = _cards(tmp_path, {
        "general.md": GENERAL,
        "ancient.md": _card("de_ancient", "T", "## A execute\n\nKeywords: entry, wejście.\nSmoke and flash, then take the site.\n"),
    })
    assert index.search("how to entry on Ancient", k=1)[0].title == "A execute"
    assert index.search("how to entry", map_name="de_ancient", k=1)[0].title == "Entry fragging"
