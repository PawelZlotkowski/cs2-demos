# Knowledge retrieval evaluation

Checks whether the coach's card search (`apps/api/app/rag/`) puts the right knowledge card near the top for questions players type, in English and Polish. Plain Python scoring, no LLM, no hosted API.

- `questions.jsonl`: 70 questions. 60 answerable (30 English, 30 Polish; 20 Ancient, 20 Anubis, 20 general) and 10 out of scope (other maps, cheaters, bans, hardware, skins, exact lineups) kept for the later answer-level check that the coach says it has no notes.
- `run_retrieval.py`: builds a throwaway index from `data/knowledge/`, searches each answerable question (its text, `map` and `side`, k=5) and reports hit@1, hit@3, hit@5 and MRR overall, per language and per group, with 95% bootstrap intervals (1,000 resamples, fixed seed). It lists every question whose first gold card is not at rank 1, with the top 3 cards returned, and writes the same to `eval/results/knowledge-retrieval-<mode>.json`.

The questions were written by a model in the style of the research notes, not sampled from real players. Replace and extend them with logged player questions as soon as there are any.

## Run

From the repo root, with the API virtualenv:

```bash
apps/api/.venv/Scripts/python.exe eval/knowledge/run_retrieval.py           # keyword (FTS5) only
apps/api/.venv/Scripts/python.exe eval/knowledge/run_retrieval.py --dense   # plus bge-m3 at RR_EMBED_URL
```

Dense mode needs a local embedding server (`RR_EMBED_URL`, default `http://127.0.0.1:8081/v1`, model `bge-m3`) and stops with a message if none answers. Otherwise the runner always exits 0: it is a report, not a gate. With about 60 scored questions, intervals are wide (roughly ±12 points); do not call a change a win inside them.

Tests: `cd apps/api && .venv/Scripts/python.exe -m pytest ../../eval/tests/test_knowledge_eval.py -q`

## Add a question

One JSON object per line:

```json
{"id": "anc-21", "lang": "pl", "question": "jak grac B na ancient", "map": null, "side": null, "group": "ancient", "answerable": true, "gold": ["de_ancient/t-side.md#Entry on B site"]}
```

- Write the question first, the way a player would type it, then open the cards and label it. Do not reword it to match a card.
- `map`: the match the player has open (`de_ancient`, `de_anubis`), or `null` when the question names the map itself. `side`: `"T"` or `"CT"` only when the player's side in that match is known.
- `group`: `ancient`, `anubis`, `general` or `out_of_scope`.
- `gold`: one to three cards that contain the answer, as `file#heading` relative to `data/knowledge/`. Ids are resolved at run time, so renaming a heading breaks the label and the test says which one.
- No card answers it: keep it with `"gold": [], "gap": true` and a `note`; it counts as a content gap, not a miss.
- Out of scope: `"answerable": false`, `"gold": []`, `"group": "out_of_scope"`.
- The test pins the counts (30/30 languages, 20/20/20 groups, 10 out of scope); update it when you grow the set on purpose.
