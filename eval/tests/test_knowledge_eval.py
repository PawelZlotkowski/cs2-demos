from __future__ import annotations

from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "knowledge"))
from run_retrieval import gold_ids, load_questions, score  # noqa: E402

QUESTIONS = load_questions()


def test_ids_unique_and_fields_valid():
    assert len({q["id"] for q in QUESTIONS}) == len(QUESTIONS) == 70
    for q in QUESTIONS:
        assert q["lang"] in ("en", "pl")
        assert q["map"] in (None, "de_ancient", "de_anubis")
        assert q["side"] in (None, "T", "CT")
        assert len(q["gold"]) <= 3
        if not q["answerable"]:
            assert q["group"] == "out_of_scope" and q["gold"] == []
        elif not q["gold"]:
            assert q.get("gap") is True


def test_every_gold_reference_resolves():
    refs = gold_ids()
    missing = [(q["id"], g) for q in QUESTIONS for g in q["gold"] if g not in refs]
    assert not missing


def test_counts_match_targets():
    answerable = [q for q in QUESTIONS if q["answerable"]]
    assert Counter(q["lang"] for q in answerable) == {"en": 30, "pl": 30}
    assert Counter(q["group"] for q in answerable) == {"ancient": 20, "anubis": 20, "general": 20}
    assert sum(1 for q in QUESTIONS if not q["answerable"]) == 10


def test_scoring_on_a_hand_made_example():
    # ranks 1, 3, miss, 5 -> hit@1 1/4, hit@3 2/4, hit@5 3/4, MRR (1 + 1/3 + 0 + 1/5) / 4
    s = score([1, 3, None, 5])
    assert s["n"] == 4
    assert s["hit@1"] == 0.25 and s["hit@3"] == 0.5 and s["hit@5"] == 0.75
    assert abs(s["mrr"] - (1 + 1 / 3 + 1 / 5) / 4) < 1e-9
