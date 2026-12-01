# Existing RAG and knowledge base in Round Reviewer: audit of the repository as of 30 November 2026

Read-only audit of `C:\Users\pawel\Documents\cs2-demos-studio` (branch `dev`, working tree with uncommitted changes). Every source below is a file in that repository; link targets are relative to this notes file and the link text gives `file:lines`. "Audit probe" means a read-only check I ran on 30 Nov 2026 with the project's own `KnowledgeIndex` class against the committed `data/knowledge` folder, using a temporary sparse-only index outside the repository (deleted afterwards). The probes reproduce the configuration that runs in practice (no embedding server).

## 1. Ingest and index: how passages are parsed, identified, stored and searched

### Takeaway
The pipeline is small and complete for keyword search: one passage per `##` heading, a hash-based `K10000`–`K99999` id, one SQLite file with an FTS5 table, optional dense vectors stored as JSON, and reciprocal-rank fusion. The only retrieval filter is the map; `side`, `topic`, `review`, `lang` and `license` have no effect on what is returned.

### Cited Findings

**Parsing and chunking**
- Source files are every `*.md` under `data/knowledge/` (recursive), except `README.md` and `SOURCES.md`; files under a top-level `notes/` folder sort last — [ingest.py:70-83](../../apps/api/app/rag/ingest.py)
- Front matter is a flat `key: value` block between `---` lines; `#` starts a comment; no YAML lists or quotes — [ingest.py:33, 58-67](../../apps/api/app/rag/ingest.py)
- A passage is the text under one `## ` heading. Text before the first `##` is dropped, an empty section is dropped, `###` stays inside its passage. There is no size-based splitting or overlap — [ingest.py:107-119](../../apps/api/app/rag/ingest.py)
- Only four front-matter keys are read: `map` (default `all`), `side` (default `any`), `topic` (default empty), `source` (default `own notes`) — [ingest.py:93-103](../../apps/api/app/rag/ingest.py). The README confirms the other keys "are for people and the content test" — [data/knowledge/README.md:41](../../data/knowledge/README.md)
- `shown_text()` removes only the `Detectors: …` routing line before text is shown to the model or the user. The `Zones: …` and `Keywords: …` lines stay visible — [ingest.py:38-43](../../apps/api/app/rag/ingest.py)

**Passage ids and aliases**
- Id = `K` + (10000 + first 12 hex digits of SHA-256 of `"<relative file path>#<heading>"` modulo 90000). Adding, removing or reordering other passages does not change an id; renaming the file or heading does — [ingest.py:16-20, 35-37, 84-91](../../apps/api/app/rag/ingest.py)
- A hash collision moves the later passage (in sorted order) to the next free number, so one new passage can shift one old id (marked as a known shortcut in the code) — [ingest.py:87-90](../../apps/api/app/rag/ingest.py)
- On rebuild, an `aliases(old, id)` table records old id → new id for every passage whose `(file, title)` still exists under a different id (this is how the retired positional `K1…K158` ids still resolve). A renamed heading or file gets no alias — [index.py:36, 86-96](../../apps/api/app/rag/index.py)
- `get(passage_id)` resolves the id directly or through the alias table — [index.py:116-124](../../apps/api/app/rag/index.py)
- The live local index holds 158 aliases, for example `K1 → K26533` — audit probe on `.local/data/knowledge.db` (file modified 23 Nov 2026)
- Conflict: the knowledge README still says ids are positional (`K1`, `K2`, … "follow the sorted file path and heading order") — [data/knowledge/README.md:45](../../data/knowledge/README.md); the detection research record says the same — [DETECTION-QUALITY-RESEARCH-2026-11-20.md:110](../../docs/coach/DETECTION-QUALITY-RESEARCH-2026-11-20.md). The code and the course map describe the hash scheme — [GENAI-COURSE-MAP-2026-11-25.md:319-321](../../docs/planning/GENAI-COURSE-MAP-2026-11-25.md). The code is current; those two documents are stale on this point.

**Storage**
- One SQLite file, `<RR_DATA_DIR>/knowledge.db`, with tables `meta`, `passages(id, file, title, map, side, topic, source, text, vector)`, `aliases` and an FTS5 virtual table `passages_fts(id UNINDEXED, title, text, tokenize='porter unicode61')` — [index.py:30-38, 198-205](../../apps/api/app/rag/index.py)
- The index rebuilds itself when a fingerprint changes. The fingerprint hashes every `*.md` path and its bytes (including `README.md` and `SOURCES.md`, which are not excluded here), the dense/sparse mode and the id scheme — [index.py:54-70](../../apps/api/app/rag/index.py)
- `ensure()` runs before every `get` and `search`, so the folder is re-hashed on each call — [index.py:117, 127](../../apps/api/app/rag/index.py)
- Manual rebuild: `python -m app.rag.index` — [index.py:214-216](../../apps/api/app/rag/index.py); the admin panel also has `POST /admin/knowledge/rebuild` — [admin/routes.py:362-367](../../apps/api/app/admin/routes.py)

**Sparse search (BM25)**
- Tokenizer: FTS5 `porter unicode61`, that is Unicode word splitting with the English Porter stemmer — [index.py:37](../../apps/api/app/rag/index.py)
- Query construction: lower-case, split on `\w+`, drop one-letter tokens except `a` and `b`, add the bigram `"a <next word>"` / `"b <next word>"` as a phrase, then join every term with `OR` as quoted strings. There is no stop-word list, no synonym expansion and no minimum-match rule — [index.py:138-146](../../apps/api/app/rag/index.py)
- Ranking is `ORDER BY bm25(passages_fts)` with default column weights (title and text weighted equally), top 20 — [index.py:147-158](../../apps/api/app/rag/index.py)

**Dense search**
- Enabled only when `RR_EMBED_URL` is set; the client posts to `<url>/embeddings` (OpenAI-compatible, intended for llama.cpp `--embedding`) with `RR_EMBED_MODEL` (default `bge-m3`) and a 120 s timeout — [index.py:182-205](../../apps/api/app/rag/index.py), [config.py:68-71](../../apps/api/app/core/config.py)
- At build time all passages are embedded in one request as `"<title>\n<text>"`; each vector is stored as a JSON string in the `vector` column — [index.py:82-84, 99-105](../../apps/api/app/rag/index.py)
- At query time the query is embedded with one HTTP call, every stored vector is loaded and compared by cosine similarity in pure Python, top 20 — [index.py:160-179](../../apps/api/app/rag/index.py)
- The module docstring states the choice: "a few hundred passages do not need sqlite-vec yet" — [index.py:5-8](../../apps/api/app/rag/index.py)

**Fusion, filters and defaults**
- Reciprocal-rank fusion: each list adds `1 / (60 + rank + 1)` (rank from 0) per passage id; the best `k` ids are returned — [index.py:28, 126-136](../../apps/api/app/rag/index.py)
- Only filter: map. With a map name the search covers `map IN ('all', <map>)`; without one it covers every map, Mirage included — [index.py:128, 152-154, 165-167](../../apps/api/app/rag/index.py)
- `side` and `topic` are stored but never used in a query; `review`, `lang` and `license` are never read — [index.py:33-34, 126-172](../../apps/api/app/rag/index.py), [ingest.py:93-103](../../apps/api/app/rag/ingest.py)
- Defaults: `KnowledgeIndex.search` k = 4 — [index.py:126](../../apps/api/app/rag/index.py); the tool the model calls uses k = 3, range 1–6 — [tools.py:451](../../apps/api/app/coach/tools.py)
- There is no relevance threshold: any passage that matches at least one OR term can be returned.

### Inferences
- Because terms are OR-ed and no stop words are removed, rare question words can outrank the topic. Audit probe: `how` occurs in 3 of 158 passages, `entry` in 9, `hold` in 28, `site` in 85, `a` in 145, `ancient` in 0. The query "how to entry on Ancient" (map `de_ancient`) returns "Communication" first (it contains "how many… how much"), then "Entry fragging".
- A map name inside the query hurts: "how do I entry on Anubis" (map `de_anubis`) returns the Liquipedia "History" passage first, because few passages contain the word "Anubis" (the map is carried by metadata, not by text).
- Title matches get no extra weight, so "A anchor" and "B anchor" passages compete on body text only. "hold A site CT anchor" (Anubis) returned "B anchor" above "A anchor" in the probe.
- The fingerprint includes `README.md` and `SOURCES.md`, so editing either one forces a rebuild and changes the evidence version used to hide saved Ask answers (see section 2).

### Gaps
- I did not run the dense path against a real embedding server (none is configured), so its real ranking quality and latency are unknown. The only dense test uses a fake two-dimensional embedder — [test_rag.py:88-99](../../apps/api/tests/coach/test_rag.py)

## 2. Coach integration: how `search_knowledge` is exposed, called, formatted and verified

### Takeaway
Retrieval is agentic only: the model must decide to call `search_knowledge`; nothing injects passages automatically. `[K..]` citations are checked for existence and for numbers, never required, and the content of advice is not checked against the passage. The prompts frame every job around the player's own match, and none says what to do with a general "how do I play X" question.

### Cited Findings

**Exposure**
- The tool: `search_knowledge(query, map=None, k=3, match_id=None)`; `map` is an enum of `de_ancient`, `de_anubis`, `de_mirage`; the description tells the model to search in English and to cite as `[K7]` — [tools.py:445-456](../../apps/api/app/coach/tools.py)
- The tool description frames the knowledge base as passages "that explain why something is a mistake and what to do instead" — [tools.py:454-455](../../apps/api/app/coach/tools.py)
- When `map` is omitted and a `match_id` is bound, the match's map is used — [tools.py:460-461](../../apps/api/app/coach/tools.py); a test covers this — [test_runtime_audit.py:104-117](../../apps/api/tests/coach/test_runtime_audit.py)
- Result format given to the model: `{"passages": [{"id", "title", "map", "source", "text"}]}` with `text` cut at 700 characters — [tools.py:462-468](../../apps/api/app/coach/tools.py)
- Every tool is registered unchanged on the `cs2-demo` MCP server; the agent reaches tools over MCP by default (`RR_COACH_TOOLS=mcp`) — [mcp_server.py:31-34](../../apps/api/app/coach/mcp_server.py), [config.py:52-57](../../apps/api/app/core/config.py)
- `match_id` and `player_id` are bound by the agent and removed from the schema the model sees — [agent.py:8-9, 92-94, 124](../../apps/api/app/coach/agent.py), [backends.py:159-184](../../apps/api/app/coach/backends.py)
- Tool allow-lists: explanations get 8 tools including `search_knowledge`; a round-bound Ask gets 6 including it; the Coach page gets `list_matches`, `find_moments`, `get_player_history`, `search_knowledge` — [jobs.py:72, 89-102](../../apps/api/app/coach/jobs.py)

**When it is called**
- The only caller of `KnowledgeIndex.search` in the application is the tool itself — [tools.py:462](../../apps/api/app/coach/tools.py). Other users of the knowledge folder do not search: drills are read directly from `general/practice.md` by topic — [plan.py:56](../../apps/api/app/coach/plan.py), [review.py:61-62](../../apps/api/app/coach/review.py)
- Ask pre-loads the round timeline, the player's round stats and player positions into the user message, because "live Qwen and Gemma runs answered Ask without calling a single tool". Knowledge passages are not pre-loaded — [jobs.py:862-877](../../apps/api/app/coach/jobs.py)
- A second, separate context source exists: up to two human-labelled notes from other demos ("Reviewed examples from OTHER demos"), fetched from the clip labeller or `data/labels`, only for Ancient and Anubis and only when accounts are off. This is not the knowledge base and is not cited with `[K..]` — [examples.py:57-82](../../apps/api/app/coach/examples.py)
- The loop allows 6 tool steps (`RR_COACH_MAX_STEPS`), then one repair run with 2 steps, thinking off — [agent.py:104-144](../../apps/api/app/coach/agent.py), [jobs.py:703-713](../../apps/api/app/coach/jobs.py), [config.py:57](../../apps/api/app/core/config.py)

**Citation verification**
- Citation tokens: `[F12]`, `[M2:F12]`, `[m3]`, `[K<digits>]`, `[t:34.5]` — [verify.py:35-37](../../apps/api/app/coach/verify.py)
- After each run, the passages returned by `search_knowledge` in that conversation are collected (`id → text`) into the verify context — [jobs.py:715-716, 786-799](../../apps/api/app/coach/jobs.py)
- A `[K..]` id that was not returned by a tool in this run is an error ("call search_knowledge and cite an id it returns") — [verify.py:139-140](../../apps/api/app/coach/verify.py); tests — [test_verify.py:103-112](../../apps/api/tests/coach/test_verify.py), [test_jobs.py:319-341](../../apps/api/tests/coach/test_jobs.py)
- Numbers found in a cited passage's text become allowed numbers for the answer — [verify.py:307-311](../../apps/api/app/coach/verify.py)
- A sentence "states a fact" only if it contains a number or one of the zone names that appear in this player's findings; such a sentence needs any citation token (a `[K..]` is enough) — [verify.py:94, 186-195](../../apps/api/app/coach/verify.py)
- A knowledge citation is never required. `require_citation` concerns findings only, and both Ask jobs set it to False — [verify.py:148-149](../../apps/api/app/coach/verify.py), [jobs.py:550, 598](../../apps/api/app/coach/jobs.py)
- On failure: one repair attempt, then the template fallback, which restates findings — [jobs.py:703-739](../../apps/api/app/coach/jobs.py), [verify.py:474-489](../../apps/api/app/coach/verify.py)
- Saved Ask answers are tied to an evidence version that includes the knowledge fingerprint, so any corpus edit hides older saved answers — [evidence.py:11-21](../../apps/api/app/coach/evidence.py)
- The Studio resolves a `[K..]` chip through `GET /knowledge/{passage_id}` — [routes.py:446-455](../../apps/api/app/api/routes.py), [CoachText.tsx:9-10](../../apps/web/src/components/coach/CoachText.tsx), [client.ts:229](../../apps/web/src/lib/api/client.ts)

**What the prompts say**
- Ask (`answer_question.v7`): "answering the player's question about their match", two to five sentences; `search_knowledge` is listed among tools to call "only when you need more"; cite `[K..]` only for ids returned in this conversation; numbers may come from a cited passage — [answer_question.v7.md:1-3, 16, 22-23](../../apps/api/app/coach/prompts/answer_question.v7.md)
- Explain (`explain_moment.v6`): `search_knowledge` "for why it matters and what to do instead"; "a knowledge passage explains a conditional principle; it cannot prove visibility, intent or the cause of a miss in this match" — [explain_moment.v6.md:10, 12-13, 15](../../apps/api/app/coach/prompts/explain_moment.v6.md)
- Coach page (`answer_across.v3`): "answering the player's question about their play across all their analysed matches", one to four sentences; "Start with list_matches, then find_moments… and search_knowledge (in English) for what to do instead"; "If the data cannot answer the question, say so in one sentence" — [answer_across.v3.md:1-3, 10-14, 19](../../apps/api/app/coach/prompts/answer_across.v3.md)
- None of the three prompts mentions general strategy questions, map guides, or a rule that map-specific advice must come from a retrieved passage.

**Trace: "how do I entry on Ancient?" today**
- Studio Ask tab, `POST /matches/{id}/players/{pid}/ask`: needs an analysed match — [routes.py:462-476](../../apps/api/app/api/routes.py). If a round is in view the message says "Answer about round N only; your tools can only see this round", and the tools are the round set — [jobs.py:532-536, 545](../../apps/api/app/coach/jobs.py). `search_knowledge` is available and scoped to the match map. Max 5 sentences — [jobs.py:549](../../apps/api/app/coach/jobs.py)
- Coach page, `POST /players/{pid}/ask`: returns 404 unless the player has at least one analysed match — [routes.py:479-501](../../apps/api/app/api/routes.py). `match_id` is bound to `None`, so no map is inferred; the model must pass `map="de_ancient"` itself or the search covers all maps. Max 4 sentences; `[t:..]` is refused — [jobs.py:583-603](../../apps/api/app/coach/jobs.py), [verify.py:141-145](../../apps/api/app/coach/verify.py)
- What retrieval can return for Ancient: only `map: all` passages, because no passage has `map: de_ancient` (section 4). Audit probes with map `de_ancient`: "entry fragging" → "Entry fragging", "Practise opening duels", "Flashing well"; "hold A site" and "hold B site" → the identical list "Rotations and timing", "Practise using utility before fights", "Crossfires"; "Ancient" → no result; "donut cave temple" → no result.
- The one passage on the topic is three sentences long — [general/fundamentals.md:75-78](../../data/knowledge/general/fundamentals.md)

### Inferences
- The coach can produce an answer to "how do I entry on Ancient?", but it cannot be an Ancient answer from the knowledge base. Either the model retrieves the generic "Entry fragging" passage, or it writes Ancient specifics from its own memory. The verifier would accept such text when it holds no numbers and names no zone from this match's findings, so map advice from model memory passes unchecked and uncited. This conflicts with the project rule that the model must not produce facts outside findings, stats and cited passages (AGENTS.md "Do not" list).
- A general answer that happens to name a callout which also appears in the match's findings must carry a citation; if the model leaves it out twice, the player gets the template fallback, which restates findings and does not answer the question.
- On the Coach page the prompt steers the model to spend steps on `list_matches` and `find_moments` first and tells it to give up in one sentence when "the data cannot answer", so a general question is likely to be refused or answered thinly there.
- Sentence caps (5 and 4) make a real "how to entry / how to hold a site" guide impossible in one answer even with good passages.
- A user with no analysed match has no way to ask anything.
- The tool docstring's `[K7]` example is stale against five-digit ids; harmless, but it shows the model a format that no longer exists.

### Gaps
- I did not run the live model, so how often Gemma 4 26B actually calls `search_knowledge`, and with which queries, is not measured here. The traces under `.local/data/traces` would show it (`knowledge_ids` is extracted per trace — [traces.py:155](../../apps/api/app/services/traces.py)); I did not open them because they hold player data.
- How an embedding-server failure surfaces was not tested. The `tool` wrapper catches only `ToolError` — [tools.py:133-146](../../apps/api/app/coach/tools.py); the job catches any exception and falls back to templates — [jobs.py:731-737](../../apps/api/app/coach/jobs.py). RR16 lists "test missing embeddings" as open work — [FINAL-DELIVERY-PLAN.md:145](../../docs/planning/FINAL-DELIVERY-PLAN.md)

## 3. Configuration: is retrieval hybrid or sparse-only in practice?

### Takeaway
Sparse-only. No embedding server is started by the launcher, `RR_EMBED_URL` is not set anywhere in the local configuration, and the live index holds zero vectors. The single llama-server runs the chat model with a 16,384-token context.

### Cited Findings
- Settings: `knowledge_dir` (default: repo `data/knowledge`), `embed_url` (default `None`), `embed_model` (default `bge-m3`), all with the `RR_` prefix — [config.py:12, 68-71](../../apps/api/app/core/config.py)
- `apps/api/.env.example` has no `RR_EMBED_URL`, `RR_EMBED_MODEL`, `RR_KNOWLEDGE_DIR` or any `RR_LLM_*` line (56 lines, read in full) — [.env.example:1-56](../../apps/api/.env.example)
- The local `apps/api/.env` sets `RR_LLM_ENABLED=true`, `RR_LLM_MODEL=gemma-4-26b-a4b-it-ud-iq4_xs` and `RR_LLAMA_MODEL_FILE=…gemma-4-26B-A4B-it-UD-IQ4_XS.gguf`; a grep for `RR_EMBED` and `RR_KNOWLEDGE` (commented or not) finds nothing — audit probe (key names only)
- `tools/local_app.py` starts one llama-server: `--jinja -c 16384 -ctk q8_0 -ctv q8_0 --fit-target 4096`, with the comment "Keep 4 GB of VRAM free so CS2 can record next to the model" — [local_app.py:71-73](../../tools/local_app.py). There is no `--embedding` flag and no second server; the environment it gives the API has no `RR_EMBED_URL` — [local_app.py:174-196](../../tools/local_app.py)
- `start-local.ps1` only forwards `-Check`, `-Recording`, `-Llm`, `-Prod` and ports to that script — [start-local.ps1:1-10](../../start-local.ps1)
- The launcher points `RR_DATA_DIR` at `.local/data` — [local_app.py:175](../../tools/local_app.py). That index (`.local/data/knowledge.db`, modified 23 Nov 2026) has 158 passages, 0 with a vector, 158 aliases — audit probe
- `apps/api/data/knowledge.db` is a stale copy from 29 Sep 2026: 150 passages, old `K1…` ids, no `aliases` table, 0 vectors — audit probe
- `GET /system` reports "N passages, keyword search" or "hybrid search" from whether `RR_EMBED_URL` is set — [system.py:96-106](../../apps/api/app/services/system.py)
- The project's own documents agree: "the dense half is switched off and Ancient has no notes" — [DEFENCE-GUIDE-2026-11-25.md:16, 179](../../docs/planning/DEFENCE-GUIDE-2026-11-25.md); "Off because no embedding server runs: the GPU is shared by the LLM and CS2" — [GENAI-COURSE-MAP-2026-11-25.md:310-314](../../docs/planning/GENAI-COURSE-MAP-2026-11-25.md)
- Stale comment: `tools.py` still says "The 14B model has a 32k context" — [tools.py:10](../../apps/api/app/coach/tools.py); the plan's serving line is also the old Qwen3-14B at 32,768 — [AI-COACH-PLAN.md:158](../../docs/coach/AI-COACH-PLAN.md)

### Inferences
- Turning dense search on needs three things that do not exist yet: an embedding model file, a second llama-server process (or CPU serving) that fits beside a 26B chat model and CS2 on 16 GB, and `RR_EMBED_URL` in `.env` plus a line in `.env.example`.
- Every claim of "hybrid retrieval" is currently about code that has only been exercised with a fake embedder.

### Gaps
- Whether a bge-m3 GGUF or any embedding model is already downloaded on the machine was not checked (outside the repository).
- VRAM headroom for an embedding model next to Gemma 4 26B was not measured.

## 4. Content inventory and coverage matrix

### Takeaway
The corpus is 158 short English passages (about 8,100 words): 66 Mirage, 50 Anubis, 42 general, 0 Ancient. Anubis has one thin passage per site for executes, anchors, retakes and post-plants; nothing explains the entry role per site or a site hold in positional detail. All map notes are `review: draft`, written "from general CS2 knowledge, not checked in-game".

### Cited Findings

**Files, front matter and headings** (all own-note files: `source: own notes`, `license: CC-BY-4.0`, `lang: en`, `review: draft`)

| File | map / side / topic | Passages | `##` headings |
|---|---|---|---|
| [de_anubis/callouts.md](../../data/knowledge/de_anubis/callouts.md) | de_anubis / any / callouts | 16 | T spawn, B long, B main, B site, B CT, B connector, Mid, Canal, Bridge, Top mid, A water, A main, A connector, A site, CT to A, CT spawn |
| [de_anubis/t-side.md](../../data/knowledge/de_anubis/t-side.md) | de_anubis / T / t-side | 11 | Default: mid first; Default: site presence; A execute; A split through A connector; B execute; B split through B connector; Fast B rush; Lurking; Eco and force rounds; Post-plant on A; Post-plant on B |
| [de_anubis/ct-side.md](../../data/knowledge/de_anubis/ct-side.md) | de_anubis / CT / ct-side | 9 | Standard setup; A anchor; B anchor; Mid player; Early aggression; Stacking; Retake A; Retake B; Saving |
| [de_anubis/rotations.md](../../data/knowledge/de_anubis/rotations.md) | de_anubis / any / rotations | 5 | CT rotation between sites; Rotating through the connectors; T rotation through the canal; Reading rotations; Mid player timing |
| [de_anubis/utility.md](../../data/knowledge/de_anubis/utility.md) | de_anubis / any / utility | 7 | Mid smokes; A site smokes; A main flashes and molotovs; B site smokes; B main molotov; Canal and water utility; Keep utility for the post-plant |
| [de_mirage/callouts.md](../../data/knowledge/de_mirage/callouts.md) | de_mirage / any / callouts | 21 | T spawn, T ramp, Palace, A ramp, Stairs, A site, Tetris, A CT, Jungle, Connector, CT spawn, Arches, Top mid, Mid, Window, Short, T apartments, Mid loop, B apartments, B site, Market |
| [de_mirage/t-side.md](../../data/knowledge/de_mirage/t-side.md) | de_mirage / T / t-side | 12 | Default: map control first; Default: what each position learns; A execute; A split through Connector; B execute through apartments; B split through Short; Fast B apartments rush; Mid control for a late split; Lurking; Eco and force rounds; Post-plant on A; Post-plant on B |
| [de_mirage/ct-side.md](../../data/knowledge/de_mirage/ct-side.md) | de_mirage / CT / ct-side | 10 | Standard setup; A anchor; Jungle and Connector player; Window and Short player; B anchor; Early aggression; Stacking a site; Retake A; Retake B; Saving |
| [de_mirage/rotations.md](../../data/knowledge/de_mirage/rotations.md) | de_mirage / any / rotations | 5 | CT rotation from A to B; CT rotation from B to A; Mid player rotation; T rotation through Mid and Underpass; Reading a rotation |
| [de_mirage/utility.md](../../data/knowledge/de_mirage/utility.md) | de_mirage / any / utility | 10 | Window smoke; Connector and Jungle smokes; CT smoke; Stairs smoke; Firebox and Tetris molotovs; A ramp and Palace flashes; B site smokes; B apartments molotov; Short smoke and flash; Save utility for after the plant |
| [general/fundamentals.md](../../data/knowledge/general/fundamentals.md) | all / any / fundamentals | 25 | Trading; Untraded deaths; Refrag spacing; Crossfires; Counter-strafing and shooting while moving; Spray control and bursts; Using utility before dying; Dry peeks; Jiggle and shoulder peeks; Flashing well; Team flashes and self flashes; Opening duels; Entry fragging; Economy basics; Economy numbers; Saving; Rotations and timing; Retakes; Post-plant play; Varying positions; Clutches; Multi-kills; Utility damage; Crosshair placement; Communication |
| [general/practice.md](../../data/knowledge/general/practice.md) | all / any / practice | 9 | Practise counter-strafing; … peeking with help; … staying tradeable; … using utility before fights; … safer flashes; … opening duels; … economy calls; … rotating on time; … varying positions |
| [research/detection-context.md](../../data/knowledge/research/detection-context.md) | all / any / detection_context; `source: Round Reviewer research notes 2026-11-20`; `review: source-reviewed; gameplay validation pending` | 8 | Nearby trade outcomes and missed opportunities; Moving shots require an engagement and weapon context; Crouched movement is not running; Smoke spam and visibility; Utility remaining at death needs an earlier opportunity; One engagement can contain several observations; Decisions must use information available at the time; Video and telemetry alignment |
| [liquipedia/anubis.md](../../data/knowledge/liquipedia/anubis.md) | de_anubis / any / liquipedia; `source: Liquipedia: …/Anubis`; `license: CC-BY-SA-3.0`; `review: draft` | 2 | Overview; History |
| [liquipedia/mirage.md](../../data/knowledge/liquipedia/mirage.md) | de_mirage / any / liquipedia; CC-BY-SA-3.0; draft | 8 | Overview; Bombsite A, T-side approach; Bombsite A, CT-side approach; Mid; Mid, T-side approach; Mid, CT-side approach; Bombsite B, T-side approach; Bombsite B, CT-side approach |

Non-passage files in the folder: `README.md`, `SOURCES.md`, `fetch_liquipedia.py`, `research-sources-2026-11-20.json` — folder listing.

- Size (audit probe via `load_passages`): 158 passages; by map `de_mirage` 66, `de_anubis` 50, `all` 42; 8,078 words in total; mean 51 words, minimum 24, maximum 129; 43,767 characters of shown text. Two passages exceed the tool's 700-character cut and are truncated for the model: Liquipedia Anubis "History" (734) and "Nearby trade outcomes and missed opportunities" (732).
- The course map states the same split: "158 passages (Mirage 66, Anubis 50, general 42, Ancient 0)" — [GENAI-COURSE-MAP-2026-11-25.md:303](../../docs/planning/GENAI-COURSE-MAP-2026-11-25.md)
- Count discrepancy: the README table and TASKS say "49 Anubis" and "General 25" — [data/knowledge/README.md:53-58](../../data/knowledge/README.md), [TASKS.md:58](../../docs/coach/TASKS.md). The files hold 48 own-note Anubis passages plus 2 Liquipedia, and general holds 25 + 9 + 8.
- **No Ancient folder and no Ancient passage.** `data/knowledge/` contains `de_anubis`, `de_mirage`, `general`, `liquipedia`, `research`; there is no `de_ancient` and no `notes` folder — folder listing. No front matter has `map: de_ancient` — grep over `data/knowledge/**/*.md`. The word "ancient" matches 0 of 158 indexed passages — audit probe. `SOURCES.md` says "Ancient knowledge coverage remains a delivery gap" — [SOURCES.md:14](../../data/knowledge/SOURCES.md)
- Rule against lineups: "No exact grenade lineups: they change with patches and belong in-game" — [data/knowledge/README.md:47](../../data/knowledge/README.md); the utility file repeats it: "Lineups are left out on purpose; learn them in-game" — [de_anubis/utility.md:13](../../data/knowledge/de_anubis/utility.md)
- Review status: "The original map/general corpus is a first draft written from general CS2 knowledge, not checked in-game… Before relying on the corpus in evaluation, a player should read each map file, fix callouts… and set `review: checked`" — [data/knowledge/README.md:60-62](../../data/knowledge/README.md). No file has `review: checked` — grep of front matter.
- Other authoring rules: one idea per passage, under about 150 words; first line `Zones: …` (names exactly as in the zone JSON) or `Detectors: …`; write in English; "the coach may quote a number only from a passage it cited, so check every number you write" — [data/knowledge/README.md:42-46](../../data/knowledge/README.md)
- Three research passages carry a `Keywords:` line that mixes English and Polish search terms (for example "wymiana, brak trade, kolega", "strzelanie w ruchu, karabin, pistolet", "kucanie") — [research/detection-context.md:16, 22, 28](../../data/knowledge/research/detection-context.md)
- Depth sample, Anubis: "A execute" is three sentences (smoke CT to A and A connector, flash out of A main, second group from A water, plant behind cover) — [de_anubis/t-side.md:23-26](../../data/knowledge/de_anubis/t-side.md); "A anchor" is three sentences and "B anchor" two (delay with utility, fall back, do not trade one for one) — [de_anubis/ct-side.md:18-26](../../data/knowledge/de_anubis/ct-side.md)
- Depth sample, general: "Entry fragging" is three sentences (goes first, needs utility and a trade partner, a traded entry is a fair exchange) — [general/fundamentals.md:75-78](../../data/knowledge/general/fundamentals.md)
- User notes: the Coach page's Knowledge tab can append notes to `data/knowledge/notes/<map>.md` (admin role; map may be `de_ancient`), with front matter that has only `map`, `side`, `topic`, `source` — [services/knowledge.py:77-95](../../apps/api/app/services/knowledge.py), [contracts.py:893-897](../../apps/api/app/models/contracts.py), [auth/deps.py:46](../../apps/api/app/auth/deps.py). No such file exists today.
- Liquipedia fetcher maps only `mirage` and `anubis` to a map key; any other page (Ancient) would be tagged `map: all` — [fetch_liquipedia.py:33, 113](../../data/knowledge/fetch_liquipedia.py)

**Coverage matrix** (✓ = a dedicated passage exists; thin = one passage of two or three sentences; ✗ = nothing)

| Topic | de_ancient | de_anubis | de_mirage (legacy) | general (`all`) |
|---|---|---|---|---|
| Callouts (one per zone) | ✗ | ✓ 16 of 16 zones | ✓ 21 of 21 zones | n/a |
| T: default / map control | ✗ | ✓ 2 | ✓ 2 | ✗ |
| T: entry or execute on A | ✗ | thin: A execute, A split | thin: A execute, A split (+ Liquipedia A, T-side) | thin: Entry fragging, Opening duels, Refrag spacing |
| T: entry or execute on B | ✗ | thin: B execute, B split, Fast B rush | thin: B execute, B split, Fast B rush (+ Liquipedia B, T-side) | same three general passages |
| T: entry role per site (which angles to clear, order, who trades) | ✗ | ✗ | ✗ | ✗ (role described only in general terms) |
| CT: hold A site | ✗ | thin: A anchor (3 sentences) | thin: A anchor, Jungle and Connector player (+ Liquipedia A, CT-side) | thin: Crossfires |
| CT: hold B site | ✗ | thin: B anchor (2 sentences) | thin: B anchor (+ Liquipedia B, CT-side) | thin: Crossfires |
| CT: positions, angles, crossfire setups per site | ✗ | ✗ | ✗ | ✗ |
| CT: standard setup / stacking / early aggression | ✗ | ✓ 3 | ✓ 3 | ✗ |
| Mid control (T and CT) | ✗ | ✓ Default: mid first, Mid player, Mid smokes, Mid player timing | ✓ Mid control for a late split, Window and Short player, Window smoke (+ 3 Liquipedia) | ✗ |
| Retakes per site | ✗ | thin: Retake A, Retake B | thin: Retake A, Retake B | thin: Retakes |
| Post-plant per site (T) | ✗ | thin: A, B | thin: A, B | thin: Post-plant play |
| Rotations | ✗ | ✓ 5 | ✓ 5 | thin: Rotations and timing |
| Utility purpose and timing (no lineups) | ✗ | ✓ 7 | ✓ 10 | ✓ Using utility before dying, Flashing well, Team flashes, Utility damage |
| Economy | ✗ | thin: Eco and force rounds (T only), Saving (CT) | same | ✓ Economy basics, Economy numbers, Saving |
| Roles (entry, support, lurker, AWPer, anchor, IGL) | ✗ | partial: anchors, mid player, lurker | partial: anchors, mid players, lurker | thin: Entry fragging only |
| Pistol rounds | ✗ | ✗ | ✗ | ✗ |
| Anti-eco / playing against a save | ✗ | ✗ | ✗ | ✗ |
| Common mistakes per map | ✗ | ✗ (no dedicated passage) | ✗ | detector-linked fundamentals and 8 detection-context notes |
| Mechanics (counter-strafe, spray, crosshair, peeks) | n/a | n/a | n/a | ✓ 5 |
| Clutches, communication, multi-kills | n/a | n/a | n/a | ✓ 3 |
| Practice drills | ✗ | ✗ | ✗ | ✓ 9 (keyed to detectors, used by the Plan and wrap-up) |

Matrix cells are derived from the heading lists above and from reading [de_anubis/t-side.md](../../data/knowledge/de_anubis/t-side.md), [de_anubis/ct-side.md](../../data/knowledge/de_anubis/ct-side.md), [de_anubis/utility.md](../../data/knowledge/de_anubis/utility.md) and [general/fundamentals.md](../../data/knowledge/general/fundamentals.md) in full. Mirage cells are judged from headings only.

### Inferences
- For the owner's four example questions the corpus offers: Ancient entry → one generic passage; Anubis entry → "A execute" / "B execute" plus the generic entry passage, none of which tells an entry player where to go or what to clear; hold A / hold B on Anubis → one short anchor passage each; hold A / hold B on Ancient → nothing map-specific.
- Mirage is out of delivery scope (AGENTS.md) but is 42% of the corpus and is returned whenever a search is unscoped (probe: "how do I hold A site" with no map returned a Mirage passage second).
- The Anubis map notes closely mirror the Mirage notes in structure (same five files, near-identical heading lists), which fits the README's description of a first draft from general knowledge and suggests the Anubis details were not derived from play on the map.
- The `Zones:` line gives every map passage exact callout tokens, so a query that names callouts ("A main", "B connector") retrieves well; a query phrased as a goal ("hold", "entry") depends on those words appearing in the three-sentence body.

### Gaps
- I did not judge whether the Anubis advice is correct for the current map version; no reviewer has either (all `review: draft`).
- I did not read the Mirage files or `rotations.md` / `callouts.md` bodies line by line.

## 5. Zone names and the knowledge content test

### Takeaway
Ancient has 20 draft zones and Anubis 16; the content test already ties passages to zone and detector names, but it only knows Mirage and Anubis and will fail as soon as an Ancient file is added unless it is updated.

### Cited Findings
- Ancient zones (20): Elbow, Tunnel, Top mid, Ramp, Water, T upper, Temple, T lower, Donut, House, Ruins, Cave, A main, Alley, T spawn, B site, CT spawn, Mid, T ramp, A site — audit probe of [de_ancient.json](../../apps/api/app/maps/zones/de_ancient.json)
- The Ancient file is marked `"draft": true`; polygons were "built from Valve's nav place names… renamed to community callouts. Temple and Elbow are hand-split" — [de_ancient.json:4-5](../../apps/api/app/maps/zones/de_ancient.json). The runbook adds: "Its named callout polygons and reviewed map-specific knowledge still need work; unnamed areas are deliberately not assigned invented callouts" — [LOCAL-V1-RUNBOOK.md:28](../../docs/LOCAL-V1-RUNBOOK.md)
- Anubis zones (16): CT spawn, A site, CT to A, A connector, A main, A water, Top mid, Bridge, Canal, Mid, B connector, B CT, B site, B main, B long, T spawn; also `"draft": true` — audit probe of [de_anubis.json](../../apps/api/app/maps/zones/de_anubis.json)
- The Anubis callouts file has exactly one passage per zone (16 of 16) — heading list in section 4
- Content test rules — [test_knowledge_base.py](../../apps/api/tests/knowledge/test_knowledge_base.py):
  - required front-matter keys `map, side, topic, source, license, lang, review` (line 17)
  - `map` must be one of `de_mirage`, `de_anubis`, `all` (line 55); `side` one of `T, CT, any` (56); `lang` one of `en, pl, nl` (57)
  - no duplicate headings in a file, no empty section, own-note sections at most 180 words (59-64)
  - per map (parametrised for Mirage and Anubis only, line 70): at least 40 sections (18, 89); every name on a `Zones:` line must be a zone of that map, plus the sub-callout `Firebox` (83-88); every zone must have a callouts section titled exactly with the zone name (90)
  - every `Detectors:` name must be a real detector and every detector must be covered by some passage (93-105)
- A second test asserts the set of maps in the committed corpus equals `{all, de_mirage, de_anubis}` — [test_rag.py:65-69](../../apps/api/tests/coach/test_rag.py)

### Inferences
- Adding `data/knowledge/de_ancient/*.md` with `map: de_ancient` breaks two tests as written (`test_knowledge_base.py:55` and `test_rag.py:68`). Both need a one-line change, and the per-map parametrisation should gain `de_ancient` so Ancient gets the same zone checks.
- The "40 sections per map" bar counts Liquipedia passages too (Anubis reaches 50 only with them, 48 without).
- A UI-added note file would fail the required-keys check (it lacks `license`, `lang`, `review`), since notes are written into the repository's `data/knowledge/notes/` when `RR_KNOWLEDGE_DIR` is unset.
- Ancient passages can only name the 20 draft zones on a `Zones:` line. Common Ancient callouts that are not zones would be rejected by the test unless added to the allowed sub-callout set.

### Gaps
- Whether the 20 Ancient zone names match how the owner and Aleksander call positions in play is not recorded anywhere I found.

## 6. Planning documents: what is planned but not built

### Takeaway
The plan promised hybrid retrieval in `sqlite-vec` with a local multilingual embedder, player memory, an optional reranker and a retrieval evaluation. Built: BM25, the optional dense code path, RRF, the tool and citation checks. Not built or not done: an embedding server, `sqlite-vec`, the reranker, retrieval evaluation, review-status gating, Ancient content and the in-game review. RR11 and RR16 (due 4 and 7 November) are described as open in every later status document.

### Cited Findings
- Plan section 7: knowledge base of own notes per map plus fundamentals plus Liquipedia; "Player memory: past findings and explanations per player"; embeddings from a local model (`bge-m3` or `multilingual-e5-large`) served by llama.cpp `--embedding` or sentence-transformers; store "SQLite + `sqlite-vec`"; hybrid BM25 + dense with RRF; "optional reranker (`bge-reranker-v2-m3`) if evaluation shows it helps" — [AI-COACH-PLAN.md:183-188](../../docs/coach/AI-COACH-PLAN.md)
- Plan section 12: RAG metric "hit@k, MRR; dense vs hybrid vs +reranker" on a labelled question set; one command `python -m eval.run --config …` — [AI-COACH-PLAN.md:229-242](../../docs/coach/AI-COACH-PLAN.md)
- Stale line in the plan: "`search_knowledge` and `request_clip` are not built yet" — [AI-COACH-PLAN.md:152](../../docs/coach/AI-COACH-PLAN.md)
- TASKS: T30 "review (58 Mirage, 49 Anubis, 25 fundamentals; draft notes need an in-game check…)"; T31 "review (FTS5 BM25 plus optional dense vectors… not sqlite-vec yet)"; T32 "review (player memory is `get_player_history`)" — [TASKS.md:54-60](../../docs/coach/TASKS.md). The header says "Human-labelled quality evaluation and complete RAG remain open" — [TASKS.md:5](../../docs/coach/TASKS.md)
- Delivery plan: RR11 (Aleksander, 4 Nov) "Review knowledge for Ancient/Anubis with Pawel's in-game checks. Sources, attribution, language, map and review status are recorded; sample retrieval answers cite valid passages"; RR16 (Aleksander, 7 Nov) "Complete RAG and selected-player history retrieval. Compare keyword/hybrid on development queries, test missing embeddings, and resolve citations"; RR23 "development and held-out bilingual question/retrieval sets" — [FINAL-DELIVERY-PLAN.md:135, 145, 157](../../docs/planning/FINAL-DELIVERY-PLAN.md)
- Delivery plan targets: "150 final questions, 75 English and 75 Polish… with expected tools/passages"; report "retrieval hit rate/MRR" — [FINAL-DELIVERY-PLAN.md:97, 103](../../docs/planning/FINAL-DELIVERY-PLAN.md)
- Delivery plan on memory: "Keep scoped retrieval of the selected player's prior findings…; a general memory service and new progress/practice product are deferred" — [FINAL-DELIVERY-PLAN.md:38](../../docs/planning/FINAL-DELIVERY-PLAN.md)
- Detection research, "RAG implementation direction": the map corpus "is mainly draft Mirage/Anubis material; Ancient coverage and enforced review status remain gaps. Adding more unreviewed text would amplify the original errors"; proposes three collections (mechanical facts, conditional coaching concepts, human-reviewed example episodes), per-chunk metadata (source URL, author, reviewed date, game/map build, language, topic, conditions, exceptions, content hash), review/build/map filters at ingest or query time, EN and PL queries, BM25 against hybrid, a local reranker "only if measured retrieval improves enough to justify latency" — [DETECTION-QUALITY-RESEARCH-2026-11-20.md:105-113](../../docs/coach/DETECTION-QUALITY-RESEARCH-2026-11-20.md)
- The same record: "It does not claim a completed, human-validated RAG system" — [DETECTION-QUALITY-RESEARCH-2026-11-20.md:116](../../docs/coach/DETECTION-QUALITY-RESEARCH-2026-11-20.md)
- Source inventory: 16 entries, scope `de_ancient` and `de_anubis`, every entry `status: reference_only`, `downloaded: false`, `bulkIngestApproved: false`. Types: Leetify glossary, three Refrag pages, demoparser2, a weapon schema, three Awpy documentation pages, CSNADES Ancient and Anubis utility guides ("matching-build in-game validation required"), a Valve TrueView note, three dataset cards, HLTV results — audit probe of [research-sources-2026-11-20.json](../../data/knowledge/research-sources-2026-11-20.json)
- "External articles, videos and datasets were not mirrored" — [SOURCES.md:12](../../data/knowledge/SOURCES.md)
- Decision 16: "Self-hosted models only… No hosted LLM for the app, training-data generation or evaluation judging. Human ratings are the primary quality signal" — [19-DECISIONS.md:46-48](../../docs/handoff/19-DECISIONS.md). Decision 16 names LLMs; the embedding rule is in the plan ("Embeddings: local model") — [AI-COACH-PLAN.md:187](../../docs/coach/AI-COACH-PLAN.md), and the client is documented as "local only" — [index.py:183](../../apps/api/app/rag/index.py)
- Status at the 25 November defence: RAG "Partial: keyword search works; the dense half is written but switched off; Ancient has no map notes"; retrieval evaluation "Not started"; remaining item "run a bge-m3 server, 40 queries, BM25 vs hybrid by Hit@k and MRR… half a day" — [INTERIM-BRIEF-2026-11-25.md:30, 182, 197, 389](../../docs/planning/INTERIM-BRIEF-2026-11-25.md); same item as A6 — [IMPROVEMENT-PLAN-2026-11-22.md:70](../../docs/planning/IMPROVEMENT-PLAN-2026-11-22.md); "We cannot call it hybrid yet" — [GENAI-COURSE-MAP-2026-11-25.md:330](../../docs/planning/GENAI-COURSE-MAP-2026-11-25.md)
- Current state note: "human-labelled clip validation, map/build geometry and full RAG evaluation remain open" — [18-CURRENT-STATE.md:13](../../docs/handoff/18-CURRENT-STATE.md)

**Planned versus built**

| Item | Planned in | State in code |
|---|---|---|
| Markdown knowledge base, chunk by heading, metadata | plan §7 | Built — [ingest.py](../../apps/api/app/rag/ingest.py) |
| BM25 (FTS5) | plan §7, T31 | Built and on — [index.py:138-158](../../apps/api/app/rag/index.py) |
| Dense retrieval with a local embedder | plan §7, T31 | Code built, never run with a real model; off — section 3 |
| RRF | plan §7 | Built — [index.py:131-135](../../apps/api/app/rag/index.py) |
| `sqlite-vec` store | plan §7, T31 | Not built; vectors are JSON text compared in Python — [index.py:5-8](../../apps/api/app/rag/index.py) |
| Reranker (`bge-reranker-v2-m3`) | plan §7, optional | Not built; no reference in `apps/api/app` (grep) |
| Player memory: past findings and explanations | plan §7, T32 | Partly: structured tools `get_player_history`, `find_moments`, `list_matches`; past explanations are not retrievable; "general memory service" deferred — [TASKS.md:60](../../docs/coach/TASKS.md), [FINAL-DELIVERY-PLAN.md:38](../../docs/planning/FINAL-DELIVERY-PLAN.md) |
| `search_knowledge` tool and `[K..]` verification | T32 | Built — section 2 |
| Review-status, build and language gating | research record | Not built; "Existing review metadata is not yet enforced at retrieval time" — [data/knowledge/README.md:7](../../data/knowledge/README.md) |
| Ancient knowledge, in-game review of Anubis | RR11 | Not done — section 4 |
| Retrieval evaluation (Hit@k, MRR, BM25 vs hybrid, EN and PL) | plan §12, RR16, RR23, A6 | Not started — section 7 |
| Persisting the retrieved passage text with the trace | research record | Traces store full messages, which include tool results — [agent.py:182-198](../../apps/api/app/coach/agent.py); no separate citation snapshot store was found |

### Inferences
- RR11 and RR16 passed their dates without completion; six days remain to the 6 December hand-in, so the report's "add this" list has to be sized for days, not weeks.
- The research record's own warning ("adding more unreviewed text would amplify the original errors") is a constraint on how Ancient content should be added: reviewed and small beats large and unreviewed.
- All 16 inventoried web sources are explicitly not approved for bulk ingest, so new map content has to be original notes (possibly informed by those sources) or Liquipedia text under CC BY-SA.

### Gaps
- I found no document that records RR11 or RR16 as closed, and no named owner decision on which embedding model to serve.
- `FINAL-DELIVERY-PLAN.md` lines 15 and 92 are very long; line 92 was read, line 15 was not read in full.

## 7. Evaluation of retrieval and knowledge questions

### Takeaway
There is no retrieval-quality evaluation and no knowledge question set. What exists are unit tests of mechanics and one small top-1 check with four queries.

### Cited Findings
- `eval/` contains `compare_models.py`, `label_tool.py`, labeller and annotation tests, and one results folder (`2026-11-22-qwen-vs-gemma`); a search for `search_knowledge`, `knowledge` or `retriev` in `compare_models.py`, `label_tool.py` and the results markdown finds nothing — glob and grep of [eval/](../../eval)
- No `eval/run.py` or `eval/configs/` exists (the command named in the plan) — glob of `eval/**`; plan reference — [AI-COACH-PLAN.md:242](../../docs/coach/AI-COACH-PLAN.md)
- Retrieval unit tests — [test_rag.py](../../apps/api/tests/coach/test_rag.py): chunking by heading (32-39), subfolders (42-52), id stability when a file is added (55-62), committed corpus parses (65-69), map filter and rebuild on change (72-85), dense list fused with BM25 using a fake embedder (88-99), "A site retake" and "B site retake" return different Anubis passages (102-108), empty query (111-112)
- The only relevance check: four queries, three of them Polish or mixed ("brak trade kolega", "strzelanie w ruchu pistolet", "crouch crab walk", "nearby trade opportunity"), each asserting the top hit among `all` passages with map `de_ancient` — [test_rag.py:115-127](../../apps/api/tests/coach/test_rag.py). They pass because the target passages carry those exact words on a `Keywords:` line — [research/detection-context.md:16, 22, 28](../../data/knowledge/research/detection-context.md)
- Tool and verifier tests: `search_knowledge` returns passages and respects the map — [test_tools.py:152-157](../../apps/api/tests/coach/test_tools.py); map defaults to the match — [test_runtime_audit.py:104-117](../../apps/api/tests/coach/test_runtime_audit.py); a looked-up passage may be cited and a not-looked-up one fails — [test_jobs.py:319-341](../../apps/api/tests/coach/test_jobs.py); numbers from a cited passage — [test_verify.py:103-112](../../apps/api/tests/coach/test_verify.py); passage route — [test_coach_routes.py:95-101](../../apps/api/tests/coach/test_coach_routes.py); MCP exposure — [test_mcp_server.py:32](../../apps/api/tests/coach/test_mcp_server.py)
- Content tests (structure, zone and detector names, minimum counts) — [test_knowledge_base.py](../../apps/api/tests/knowledge/test_knowledge_base.py)
- Status tables say "Retrieval Hit@k and MRR | Missing" — [DEFENCE-GUIDE-2026-11-25.md:74](../../docs/planning/DEFENCE-GUIDE-2026-11-25.md) and "Not started" — [INTERIM-BRIEF-2026-11-25.md:197](../../docs/planning/INTERIM-BRIEF-2026-11-25.md)
- The Knowledge tab counts how many stored explanations cite each passage (`cited`) and stores "wrong passage" flags — [services/knowledge.py:35-70](../../apps/api/app/services/knowledge.py), [extras.py:55, 167-190](../../apps/api/app/repositories/extras.py)

### Inferences
- No test contains a "how do I play X" question, an Ancient map-knowledge query, or an end-to-end check that an answer's advice comes from a retrieved passage.
- The four-query test proves the keyword-line workaround works for hand-picked terms; it says nothing about free Polish questions.
- The pieces for a cheap evaluation exist: stable ids, a deterministic sparse index that needs no GPU, and traces that record which passages each run retrieved.

### Gaps
- I did not open `eval/compare_models.py` beyond the grep, so whether its question list includes knowledge-style questions under another wording is unconfirmed.
- Whether any trace-based count of `search_knowledge` usage was ever reported was not found.

## 8. Limitations visible in the code

### Takeaway
The main limits are content (no Ancient, thin Anubis, all drafts), language (English-only keyword search against Polish questions with the dense path off), ranking quality (no stop words, no title weight, no threshold, no reranker) and the coach framing (match-bound prompts, five-sentence cap, advice content unverified). Passage ids are now reasonably stable; the 16k context is not the binding constraint at the current tool limits.

### Cited Findings
- **English-only stemming against Polish questions.** The FTS tokenizer is `porter unicode61` — [index.py:37](../../apps/api/app/rag/index.py); the corpus is English by rule — [data/knowledge/README.md:44](../../data/knowledge/README.md). Mitigations in place: the tool and prompts tell the model to search in English — [tools.py:447, 456](../../apps/api/app/coach/tools.py), [answer_question.v7.md:22](../../apps/api/app/coach/prompts/answer_question.v7.md); `Keywords:` lines with Polish terms on three passages. The README relies on "bge-m3 embeddings are multilingual", which is off.
  - Audit probes (Anubis scope): "wejście pierwszy kontakt" → no result; "jak grać pierwszego na Ancient" → no result; "jak bronić A" → "A execute", "Post-plant on A", "A site smokes" (matched on the letter only; a defence question got attack passages); "jak trzymać bombsite B" → callouts "B site", "A site", then "Retake B".
- **No stop-word handling and OR semantics** — [index.py:139-146](../../apps/api/app/rag/index.py); probe document frequencies and the "Communication" result are in section 1.
- **No title boost, no phrase or proximity scoring** beyond the `a`/`b` bigram — [index.py:140-155](../../apps/api/app/rag/index.py)
- **No relevance threshold and no "nothing found" signal** short of zero matching terms — [index.py:126-136](../../apps/api/app/rag/index.py). For Ancient questions the tool silently returns general passages.
- **No reranker** — absent from `apps/api/app` (grep); planned as optional — [AI-COACH-PLAN.md:188](../../docs/coach/AI-COACH-PLAN.md)
- **No side or topic filter**, although both are stored — [index.py:33-34, 126](../../apps/api/app/rag/index.py). A CT question can return T passages (probe: "how to hold A site" on Anubis returned "Communication", then "Default: site presence" and "Post-plant on A", both T-side; "A anchor" was not in the top three).
- **Unscoped search includes Mirage** when no map is given, which is the default on the Coach page where `match_id` is bound to `None` — [index.py:128](../../apps/api/app/rag/index.py), [jobs.py:594](../../apps/api/app/coach/jobs.py)
- **Review status is not a gate**; every passage is a draft or "gameplay validation pending" and is served the same way — [data/knowledge/README.md:7, 60-62](../../data/knowledge/README.md)
- **Passage id stability**: stable across additions; a renamed heading or file changes the id without an alias; a collision can shift one id — [ingest.py:16-20, 87-90](../../apps/api/app/rag/ingest.py), [index.py:88-95](../../apps/api/app/rag/index.py). Any corpus edit (README included) changes the evidence version and hides saved Ask answers — [evidence.py:17-19](../../apps/api/app/coach/evidence.py), [index.py:54-61](../../apps/api/app/rag/index.py)
- **Corpus size**: 158 passages, about 8,100 words, mean 51 words per passage — audit probe
- **Passage text cut at 700 characters** mid-sentence, with no marker; two passages are affected today — [tools.py:465](../../apps/api/app/coach/tools.py), audit probe
- **Context budget**: llama-server runs with `-c 16384` — [local_app.py:72](../../tools/local_app.py). One search returns at most 6 × 700 characters of passage text, 3 × 700 by default — [tools.py:451, 465](../../apps/api/app/coach/tools.py). Ask also pre-loads the round timeline (capped at 60 events), round stats and player state into the prompt — [jobs.py:862-877](../../apps/api/app/coach/jobs.py), [tools.py:46-48](../../apps/api/app/coach/tools.py)
- **Answer length caps**: Ask 5 sentences, Coach page 4, explanation 4 — [jobs.py:373, 549, 597](../../apps/api/app/coach/jobs.py)
- **Advice is not checked against the passage**: the verifier checks that a cited id was retrieved and that numbers match; it has no entailment check ("not a general semantic-entailment verifier") — [verify.py:139-140, 171-173, 307-311](../../apps/api/app/coach/verify.py)
- **Zone-name check uses only this match's finding zones**, not the map's zone list, so other callouts pass uncited — [verify.py:94, 188](../../apps/api/app/coach/verify.py)
- **Language check** covers en, pl, nl by stop-word score — [verify.py:317-344](../../apps/api/app/coach/verify.py); delivery scope is English and Polish (AGENTS.md), while code and README still carry Dutch.
- **Dense path cost and robustness if enabled**: one blocking HTTP call per query, all vectors parsed from JSON and compared in Python per query, a full re-embed of the corpus in one request on any file change, all inside `ensure()` under a lock — [index.py:63-70, 82-84, 160-172, 186-190](../../apps/api/app/rag/index.py)
- **Stale documentation**: positional ids in the README and research record (section 1), counts (section 4), the "32k context" comment and Qwen serving line (section 3), plan line 152 (section 6), `.env.example` without any embedding or LLM keys (section 3).

### Inferences
- Context is not the binding limit for retrieval today: three passages are roughly 500 to 700 tokens (estimate from 700 characters each), small against 16,384. The whole corpus is about 44,000 characters, so raising `k` or the per-passage cut moderately is affordable; pre-loading several passages for a how-to question would fit. The binding limits are the sentence caps and the missing content.
- Without dense search, Polish works only when the model translates the question into good English search terms. That makes retrieval quality depend on the model's query writing, which is unmeasured.
- Because nothing signals "no map-specific knowledge", the coach cannot tell the player honestly that it has no Ancient notes; it will either answer generically or from model memory.
- The cheapest ranking fixes are local to `_sparse` (stop words for English question words, weighting the title column, dropping the map name from the query) and to `search` (a `side` filter). None needs a new service.

### Gaps
- Token counts are estimates from character counts; I did not tokenise with the Gemma tokenizer.
- Latency of `search_knowledge` in practice (re-hashing the folder on every call, MCP round trip) was not measured.
- Whether the Gemma 4 chat template and llama.cpp tool calling reliably produce `search_knowledge` calls at all was not tested in this audit.
