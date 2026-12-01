"""Retrieval evaluation for the knowledge cards: hit@1/3/5 and MRR on eval/knowledge/questions.jsonl.

    python eval/knowledge/run_retrieval.py            # keyword (FTS5) only
    python eval/knowledge/run_retrieval.py --dense    # plus bge-m3 at RR_EMBED_URL

A report, not a gate: always exits 0. Results go to eval/results/knowledge-retrieval-<mode>.json.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "apps" / "api"))

from app.rag.index import KnowledgeIndex, http_embedder  # noqa: E402
from app.rag.ingest import KNOWLEDGE_DIR, load_passages  # noqa: E402

QUESTIONS = Path(__file__).with_name("questions.jsonl")
RESULTS_DIR = ROOT / "eval" / "results"
K = 5
RESAMPLES = 1000
SEED = 20261206


def load_questions(path: Path = QUESTIONS) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def gold_ids(knowledge_dir: Path = KNOWLEDGE_DIR) -> dict[str, str]:
    """``file#heading`` -> passage id, for every card."""
    return {f"{p.file}#{p.title}": p.id for p in load_passages(knowledge_dir)}


def first_rank(returned: list[str], gold: set[str]) -> int | None:
    """1-based rank of the first gold id in ``returned``, or None."""
    return next((i for i, pid in enumerate(returned, 1) if pid in gold), None)


def score(ranks: list[int | None]) -> dict[str, float]:
    n = len(ranks)
    if not n:
        return {"n": 0}
    out: dict[str, float] = {"n": n}
    for k in (1, 3, 5):
        out[f"hit@{k}"] = sum(1 for r in ranks if r is not None and r <= k) / n
    out["mrr"] = sum(1 / r for r in ranks if r is not None) / n
    return out


def with_intervals(ranks: list[int | None], seed: int = SEED) -> dict:
    """Scores plus a 95% percentile bootstrap interval for each, resampling questions."""
    point = score(ranks)
    if not ranks:
        return point
    rng = random.Random(seed)
    samples = [score(rng.choices(ranks, k=len(ranks))) for _ in range(RESAMPLES)]
    out: dict = {"n": point["n"]}
    for metric in ("hit@1", "hit@3", "hit@5", "mrr"):
        values = sorted(s[metric] for s in samples)
        out[metric] = {
            "value": round(point[metric], 3),
            "ci95": [round(values[int(0.025 * RESAMPLES)], 3), round(values[int(0.975 * RESAMPLES) - 1], 3)],
        }
    return out


def make_embedder():
    url = os.environ.get("RR_EMBED_URL", "http://127.0.0.1:8081/v1")
    embed = http_embedder(url, "bge-m3")
    try:
        embed(["ping"])
    except Exception as exc:  # any connection or HTTP error means no usable server
        sys.exit(f"Dense mode needs a local embedding server at {url} (RR_EMBED_URL), model bge-m3: {exc}")
    return embed


def run(dense: bool) -> dict:
    questions = load_questions()
    by_ref = gold_ids()
    tmp = Path(tempfile.mkdtemp(prefix="rr-knowledge-eval-"))
    try:
        # A throwaway database, never the live one under .local/
        index = KnowledgeIndex(tmp / "knowledge.db", KNOWLEDGE_DIR, make_embedder() if dense else None)
        rows = []
        for q in questions:
            if not (q["answerable"] and q["gold"]):
                continue
            gold = {by_ref[ref] for ref in q["gold"]}
            hits = index.search(q["question"], map_name=q["map"], side=q["side"], k=K)
            rows.append({
                "id": q["id"], "lang": q["lang"], "group": q["group"], "question": q["question"],
                "gold": q["gold"], "rank": first_rank([p.id for p in hits], gold),
                "returned": [f"{p.file}#{p.title}" for p in hits],
            })
    finally:
        # shortcut: the index leaves SQLite connections open, so Windows may keep the file locked; ignore it
        shutil.rmtree(tmp, ignore_errors=True)

    def slice_of(key: str) -> dict:
        return {v: with_intervals([r["rank"] for r in rows if r[key] == v]) for v in sorted({r[key] for r in rows})}

    return {
        "mode": "dense" if dense else "sparse",
        "k": K,
        "overall": with_intervals([r["rank"] for r in rows]),
        "by_lang": slice_of("lang"),
        "by_group": slice_of("group"),
        "gap_questions": [q["id"] for q in questions if q["answerable"] and not q["gold"]],
        "out_of_scope_questions": [q["id"] for q in questions if not q["answerable"]],
        "misses": [r for r in rows if r["rank"] != 1],
        "rows": rows,
    }


def fmt(name: str, s: dict) -> str:
    if not s["n"]:
        return f"{name:<10} n=0"
    cells = "  ".join(f"{m} {s[m]['value']:.2f} [{s[m]['ci95'][0]:.2f}-{s[m]['ci95'][1]:.2f}]" for m in ("hit@1", "hit@3", "hit@5", "mrr"))
    return f"{name:<10} n={s['n']:<3} {cells}"


def report(res: dict) -> None:
    print(f"Knowledge retrieval, mode={res['mode']}, k={res['k']}, 95% bootstrap intervals ({RESAMPLES} resamples)")
    print(fmt("overall", res["overall"]))
    for title, key in (("by language", "by_lang"), ("by group", "by_group")):
        print(f"-- {title}")
        for name, s in res[key].items():
            print(fmt(name, s))
    misses = res["misses"]
    print(f"-- not at rank 1: {len(misses)} (rank shown; '-' means not in the top {res['k']})")
    for m in misses:
        print(f"[{m['id']}] rank {m['rank'] or '-'}  {m['question']!r}")
        print(f"    expected: {'; '.join(m['gold'])}")
        for i, ref in enumerate(m["returned"][:3], 1):
            print(f"    {i}. {ref}")
    print(f"Gap questions (answerable, no card): {len(res['gap_questions'])} {res['gap_questions']}")
    print(f"Out-of-scope questions (not scored here): {len(res['out_of_scope_questions'])}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dense", action="store_true", help="add bge-m3 embeddings from RR_EMBED_URL")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Polish questions on a Windows console
    res = run(args.dense)
    report(res)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / f"knowledge-retrieval-{res['mode']}.json"
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
    sys.exit(0)
