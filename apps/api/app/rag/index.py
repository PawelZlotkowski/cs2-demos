"""Hybrid knowledge index in SQLite (plan §7): FTS5 BM25, plus dense vectors
when a local embedding server is configured, fused by reciprocal rank.

- Sparse: SQLite FTS5 (``bm25``), always on, no extra service.
- Dense: optional. Set ``RR_EMBED_URL`` to an OpenAI-compatible
  ``/v1/embeddings`` endpoint (llama.cpp ``--embedding`` with bge-m3). Vectors
  are stored as JSON and loaded once per build into a NumPy matrix; a few
  hundred passages do not need sqlite-vec.
- Query: English and Polish question words are dropped, a map name sets the map
  scope and leaves the terms, Polish and slang words add English terms
  (``aliases.py``). Title outweighs ``Keywords:`` outweighs the body.

Re-index: ``python -m app.rag.index``. ``KnowledgeIndex.ensure()`` rebuilds
automatically when the markdown files change.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import threading
from collections.abc import Callable
from pathlib import Path

from app.rag.aliases import expand, fold
from app.rag.ingest import ID_SCHEME, KNOWLEDGE_DIR, Passage, keywords, load_passages, search_text

try:
    import numpy as np
except ImportError:  # the parser stack brings numpy; without it the dense leg loops in Python
    np = None

Embedder = Callable[[list[str]], list[list[float]]]
RRF_K = 60
CANDIDATES = 30
# Bump when the indexed text or FTS columns change, so existing index files rebuild
INDEX_VERSION = "fts-v2-sites"
# bm25() weights per FTS column: id, title, keywords, text
BM25_WEIGHTS = (0.0, 8.0, 4.0, 1.0)
DELIVERY_MAPS = ("all", "de_ancient", "de_anubis")
MAP_WORDS = {"ancient": "de_ancient", "anubis": "de_anubis", "mirage": "de_mirage"}
STOP_WORDS = frozenset(
    # English question words
    "how what when where why which who whom whose do does did doing done i im me my mine we us our you your "
    "he she it its they them their is are was were be been being am to the an on in at of for with from by as "
    "into onto about should shall would could can cant will wont must might may need want get got make "
    "play playing played best better good way ways tip tips some any this that these those there here "
    "and or but if then than so not no yes just also very really please help me every always keep keeps getting"
    # Polish question words and particles (folded, without diacritics)
    " jak jaki jaka jakie co czy gdzie kiedy dlaczego czemu po ktory ktora ktore na w we z ze do i o od za "
    "przy dla sie mam masz ma mozna moge mozesz powinienem powinnam trzeba jest sa byc mi mnie ja ty to ten "
    "ta te tu tam tak nie juz lepiej dobrze najlepiej grac gram gra zeby aby oraz lub albo ale bo "
    "robic zrobic robie zawsze ciagle jako"
    .split()
)
CT_WORDS = frozenset({"hold", "defend", "anchor", "retake", "rotate", "rotation"})
T_WORDS = frozenset({"entry", "execute", "take", "plant", "attack", "rush", "split"})

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS passages (
    id TEXT PRIMARY KEY, file TEXT, title TEXT, map TEXT, side TEXT, topic TEXT,
    source TEXT, text TEXT, vector TEXT
);
CREATE TABLE IF NOT EXISTS aliases (old TEXT PRIMARY KEY, id TEXT NOT NULL);
CREATE VIRTUAL TABLE IF NOT EXISTS cards_fts USING fts5(
    id UNINDEXED, title, keywords, text, tokenize='porter unicode61 remove_diacritics 2'
);
"""


def _map_of(word: str) -> str | None:
    """Map key for a folded word that names a map, Polish endings included ("anubisie", "ancienta")."""
    word = word.removeprefix("de_")
    return next((key for name, key in MAP_WORDS.items() if word.startswith(name)), None)


def infer_map(query: str) -> str | None:
    """The map a query names (``de_ancient``, ``de_anubis``, ``de_mirage``), or None."""
    return next((m for m in map(_map_of, re.findall(r"\w+", fold(query))) if m), None)


def _named_side(query: str) -> str | None:
    """A side the player names outright: "jako CT", "as T", "on t side". A bare lower-case "t" is not one ("don't")."""
    raw = re.findall(r"\w+", query)
    low = [w.lower() for w in raw]
    if {"ct", "cts"} & set(low):
        return "CT"
    for r, prev, nxt in zip(raw, ["", *low], [*low[1:], ""]):
        if r == "T" or (r == "t" and (nxt.startswith("sid") or prev in ("jako", "as", "na", "on"))):
            return "T"
    return None


def _side_hint(terms: list[str]) -> str | None:
    ct, t = bool(CT_WORDS.intersection(terms)), bool(T_WORDS.intersection(terms))
    return "CT" if ct and not t else "T" if t and not ct else None


def infer_side(query: str) -> str | None:
    """The side a question is about, from a named side or its verbs (hold/bronić -> CT, entry/wejść -> T)."""
    return _named_side(query) or _side_hint(_query_terms(query))


class KnowledgeIndex:
    def __init__(self, db_path: Path, knowledge_dir: Path | None = None, embedder: Embedder | None = None) -> None:
        self.db_path = db_path
        self.knowledge_dir = knowledge_dir or KNOWLEDGE_DIR
        self.embedder = embedder
        self._lock = threading.Lock()
        self._fp = ""
        self._vectors: tuple[str, list[str], list[str], object] | None = None  # (fingerprint, ids, maps, matrix)

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.executescript(SCHEMA)
        return conn

    def _fingerprint(self) -> str:
        h = hashlib.sha256()
        for path in sorted(self.knowledge_dir.rglob("*.md"), key=lambda p: p.relative_to(self.knowledge_dir).as_posix()):
            h.update(path.relative_to(self.knowledge_dir).as_posix().encode())
            h.update(path.read_bytes())
        h.update(b"dense" if self.embedder else b"sparse")
        h.update(ID_SCHEME.encode())
        h.update(INDEX_VERSION.encode())
        return h.hexdigest()

    def ensure(self) -> None:
        """Rebuild when the knowledge files (or the embedder setting) changed."""
        fp = self._fingerprint()
        with self._lock:
            with self._connect() as conn:
                row = conn.execute("SELECT value FROM meta WHERE key = 'fingerprint'").fetchone()
            if not row or row[0] != fp:
                self._build(fp)
            self._fp = fp

    def evidence_version(self) -> str:
        """Fingerprint sources without rebuilding or invoking an embedding model."""
        return self._fingerprint()

    def rebuild(self) -> int:
        with self._lock:
            return self._build(self._fingerprint())

    def _build(self, fingerprint: str) -> int:
        passages = load_passages(self.knowledge_dir)
        vectors: list[list[float] | None] = [None] * len(passages)
        if self.embedder and passages:
            vectors = list(self.embedder([f"{p.title}\n{keywords(p.text)}\n{search_text(p)}" for p in passages]))
        with self._connect() as conn:
            conn.execute("DROP TABLE IF EXISTS passages_fts")  # index files from before INDEX_VERSION fts-v2
            # Stored answers cite the ids they were given; keep each retired id pointing at the
            # same file and heading under its new id (e.g. old positional K108 -> K93458).
            new_ids = {(p.file, p.title): p.id for p in passages}
            conn.executemany(
                "INSERT OR REPLACE INTO aliases VALUES (?, ?)",
                [
                    (old, new_ids[(file, title)])
                    for old, file, title in conn.execute("SELECT id, file, title FROM passages")
                    if (file, title) in new_ids and new_ids[(file, title)] != old
                ],
            )
            conn.execute("DELETE FROM passages")
            conn.execute("DELETE FROM cards_fts")
            conn.executemany(
                "INSERT INTO passages VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (p.id, p.file, p.title, p.map, p.side, p.topic, p.source, p.text, json.dumps(v) if v else None)
                    for p, v in zip(passages, vectors)
                ],
            )
            conn.executemany(
                "INSERT INTO cards_fts (id, title, keywords, text) VALUES (?, ?, ?, ?)",
                [(p.id, _site_tags(p.title, title=True), keywords(p.text), _site_tags(search_text(p))) for p in passages],
            )
            conn.execute(
                "INSERT INTO meta VALUES ('fingerprint', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (fingerprint,),
            )
        self._vectors = None
        return len(passages)

    def get(self, passage_id: str) -> Passage | None:
        self.ensure()
        with self._connect() as conn:
            alias = conn.execute("SELECT id FROM aliases WHERE old = ?", (passage_id,)).fetchone()
            row = conn.execute(
                "SELECT id, file, title, map, side, topic, source, text FROM passages WHERE id IN (?, ?) ORDER BY id = ? DESC",
                (passage_id, alias[0] if alias else passage_id, passage_id),
            ).fetchone()
        return Passage(*row) if row else None

    def search(self, query: str, *, map_name: str | None = None, side: str | None = None, k: int = 4) -> list[Passage]:
        """Best ``k`` passages. ``map_name`` None: the map the query names, else Ancient, Anubis and general.

        ``side`` ("T"/"CT") ranks that side and ``any`` first and fills up from the other side;
        without it, words such as hold/bronić or entry/wejście give a soft preference that never excludes.
        """
        self.ensure()
        side = side.upper() if side else None
        map_name = map_name or infer_map(query)
        maps = ("all", map_name) if map_name else DELIVERY_MAPS
        terms = _query_terms(query)
        sparse = self._sparse(terms, maps, limit=CANDIDATES)
        # The dense leg embeds the player's own wording; bge-m3 is multilingual
        dense = self._dense(query, maps, limit=CANDIDATES) if self.embedder else []
        scores: dict[str, float] = {}
        for ranking in (sparse, dense):
            for rank, pid in enumerate(ranking):
                scores[pid] = scores.get(pid, 0.0) + 1.0 / (RRF_K + rank + 1)
        if not scores:
            return []
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT id, file, title, map, side, topic, source, text FROM passages WHERE id IN ({','.join('?' * len(scores))})",
                list(scores),
            ).fetchall()
        found = {r[0]: Passage(*r) for r in rows}
        hint = None if side else _named_side(query) or _side_hint(terms)
        named = infer_map(query)
        # shortcut: fixed soft factors (other side 0.8, general cards 0.9 when the question names a map);
        # tune them once the EN/PL eval set exists
        for pid, p in found.items():
            if hint and p.side not in (hint, "any"):
                scores[pid] *= 0.8
            if named and p.map == "all":
                scores[pid] *= 0.9
        ranked = sorted(found.values(), key=lambda p: (side is not None and p.side not in (side, "any"), -scores[p.id]))
        return ranked[:k]

    def _sparse(self, terms: list[str], maps: tuple[str, ...], limit: int) -> list[str]:
        if not terms:
            return []
        match = " OR ".join(f'"{t}"' for t in terms)
        sql = (
            "SELECT f.id FROM cards_fts f JOIN passages p ON p.id = f.id "
            f"WHERE cards_fts MATCH ? AND p.map IN ({','.join('?' * len(maps))}) "
            f"ORDER BY bm25(cards_fts, {', '.join(map(str, BM25_WEIGHTS))}) LIMIT ?"
        )
        with self._connect() as conn:
            return [r[0] for r in conn.execute(sql, [match, *maps, limit]).fetchall()]

    def _dense(self, query: str, maps: tuple[str, ...], limit: int) -> list[str]:
        assert self.embedder is not None
        if self._vectors is None or self._vectors[0] != self._fp:
            with self._connect() as conn:
                rows = conn.execute("SELECT id, map, vector FROM passages WHERE vector IS NOT NULL").fetchall()
            vecs = [json.loads(v) for _, _, v in rows]
            if np is not None and vecs:
                m = np.asarray(vecs, dtype=np.float32)
                vecs = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12)
            self._vectors = (self._fp, [r[0] for r in rows], [r[1] for r in rows], vecs)
        _, ids, card_maps, vecs = self._vectors
        if not ids:
            return []
        qv = self.embedder([query])[0]
        if np is not None:
            sims = (vecs @ np.asarray(qv, dtype=np.float32)).tolist()
        else:
            sims = [_cosine(qv, v) for v in vecs]
        scored = sorted(((s, pid) for s, pid, m in zip(sims, ids, card_maps) if m in maps), key=lambda x: -x[0])
        return [pid for _, pid in scored[:limit]]


def _query_terms(query: str) -> list[str]:
    """FTS terms: content words, map names dropped (they set the scope), Polish/slang aliases added."""
    raw = re.findall(r"\w+", query)
    words = [fold(w) for w in raw]
    # Site letters become the "sitea"/"siteb" tokens the index adds after card site letters, so
    # "A site retake" and "B site retake" differ and the article "a" matches nothing
    # A lower-case "a" is the site only where it cannot be the article: before site/main, or as the last word
    sites = [
        f"site{w}" for r, w, n in zip(raw, words, [*words[1:], ""])
        if r in ("A", "B", "b") or (r == "a" and n in ("site", "main", ""))
    ]
    content = [w for w in words if len(w) > 1 and w not in STOP_WORDS and not _map_of(w)]
    terms = list(dict.fromkeys(content + sites))
    return terms + [t for t in expand(content) if t not in terms]


def _site_tags(text: str, title: bool = False) -> str:
    """Add "sitea"/"siteb" after a capital site letter; a capital A that starts a body sentence is the article."""
    return re.sub(
        r"(^|[.!?]\s+)?\b([AB])\b",
        lambda m: m[0] if m[1] is not None and not title else f"{m[0]} site{m[2].lower()}",
        text,
        flags=re.MULTILINE,
    )


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def http_embedder(url: str, model: str) -> Embedder:
    """OpenAI-compatible ``/v1/embeddings`` (llama.cpp ``--embedding``), local only."""
    import httpx

    def embed(texts: list[str]) -> list[list[float]]:
        r = httpx.post(f"{url.rstrip('/')}/embeddings", json={"model": model, "input": texts}, timeout=120)
        r.raise_for_status()
        data = sorted(r.json()["data"], key=lambda d: d["index"])
        return [d["embedding"] for d in data]

    return embed


_default: KnowledgeIndex | None = None


def default_index() -> KnowledgeIndex:
    global _default
    if _default is None:
        from app.core.config import settings

        embedder = http_embedder(settings.embed_url, settings.embed_model) if settings.embed_url else None
        _default = KnowledgeIndex(settings.data_dir / "knowledge.db", settings.knowledge_dir, embedder)
    return _default


def use_index(index: KnowledgeIndex | None) -> None:
    """Swap the index (tests)."""
    global _default
    _default = index


if __name__ == "__main__":
    n = default_index().rebuild()
    print(f"Indexed {n} passages from {default_index().knowledge_dir}")
