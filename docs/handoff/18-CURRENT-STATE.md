# 18 Current state

20 November 2026 labeller follow-up: corrected parsing, supporting clip
context and video validation on `codex/labeller-recording`. Recorder unchanged;
CS2/HLAE compatibility still needs a recipient capture check. See the
[tested handoff correction](../coach/LABELLER-HANDOFF-2026-11-20.md#parser-context-and-video-correction).
This update does not change the historical Studio milestone status below.

Related: [15 Implementation](./15-IMPLEMENTATION-ARCHITECTURE.md), [17 Testing](./17-TESTING-QA.md), [19 Decisions](./19-DECISIONS.md), [24 MVP Architecture](./24-MVP-ARCHITECTURE.md), [replay architecture](../replay/replay-architecture.md), [demo parser](../replay/demo-parser.md), [csdm video](../replay/csdm-video.md)

As of 26 September 2026 (AI Coach phase 1 on branch `claude/coach-phase-1-hrt6pm` and phase 2 on `claude/coach-phase-2-r2gzvt`, both in review; CS:DM gameplay clips merged on `development`; Demo Replay milestone verified 25 Sep). Runnable monorepo: `apps/web`, `apps/api`, `apps/mcp`. UI reference remains [`prototype/analysis-studio.html`](../../prototype/analysis-studio.html) — do not treat it as the live app.

## Detection quality update on 20 November 2026

**Extended audit completed:** 102 permitted training files checked (100 usable; two first fragments have no selectable players); four fresh full analyses cover 93 rounds. All **85** current grouped labeller clips are ready, decoded and exported with no integrity/overlap errors. The additional 28 clips received timestamped frame inspection. Stale Ask/knowledge citations, stale annotation saves, legacy default profile, long-chain overlap, historical footage duplicates, selected POV reuse and native capture watchdog faults were corrected. All original human revisions survive. Combined regressions: 464 passed / 3 skipped; final recorder follow-up: 19 passed. [Full audit, exact limits and presentation gates](../coach/SHOWCASE-READINESS-AUDIT-2026-11-20.md). The staged 57-clip result below records the earlier checkpoint.

Owner-assigned corrections now use a living selected player's nearby teammate death (within 5 m), distinct trade outcomes, and a conservative rifle-combat movement signal. Uncertain trade/movement observations are context, not automatically proven mistakes. Positive trades and personal trade counts share the proximity rule; missing positions abstain. The ranker and agent verifier reject duplicate evidence and overlapping selected windows. Policy: `local-v1.1`.

Eight conditional knowledge passages, corrected fundamentals, versioned uncertainty prompts and a 16-source research inventory support RR11–RR13/RR16. [Detailed research and validation](../coach/DETECTION-QUALITY-RESEARCH-2026-11-20.md). Cached telemetry smoke is not a precision/recall result. Existing stored reviews require a fresh analysis; human-labelled clip validation, map/build geometry and full RAG evaluation remain open. The September status below is historical.

The owner's follow-up refresh is now applied: five Studio reviews and five prepared labeller profiles were recalculated; 57 grouped personal clips are ready (16 Ancient, 20 + 21 Anubis). A visual frame audit covered 20 observations from 18 files, including a successful nearby trade and interrupted/no-trade outcomes. New batches have no overlapping windows or repeated evidence IDs. Old snapshots and all existing labeller labels were retained. [Clip audit, exact scope and remaining limits](../coach/DETECTION-QUALITY-CLIP-AUDIT-2026-11-20.md). Two historical non-owner profiles have paused recording queues; two roster-only imports were not parsed or assigned a player.

## Implemented (Demo Replay — monorepo)

- **Upload → process → Radar:** `.dem` / `.dem.zst` upload, zstd decompress, **demoparser2** parse, normalise to round replay JSON on disk.
- **Processing states:** `uploaded` → `decompressing` → `decompressed` → `parsing` → `normalizing` → `awaiting_player` → `detecting` → (`selecting` → `explaining`, only with `RR_LLM_ENABLED=true`) → `complete` | `failed`. Radar loads from `awaiting_player`. `recording` exists in the enum but is not used yet.
- **Replay APIs:** match metadata, `/rounds`, `/rounds/{id}/replay`, `/events`; Pydantic contracts mirrored in TypeScript.
- **Gameplay clips (async):** once the Radar is ready, optional Windows CS:DM / stub worker records per-round POV MP4s (`/clips`, Range streaming). See [csdm-video.md](../replay/csdm-video.md).
- **Web studio:** stage-first Radar **or** Gameplay, shared playback clock (video-as-master in Gameplay mode), Gameplay|Radar segmented control, position + yaw interpolation, timeline seek, speeds 0.5/1/2/4×; Mirage + Anubis world→radar transforms.
- **Persistence:** SQLite match rows + filesystem uploads/work/replay/clips blobs (`data/…`).
- **Tests:** API `pytest` (incl. stub clip worker + Range; real `1-5696bfd6-….dem.zst` E2E when present); web typecheck/build green.
- **Docs:** [demo-parser](../replay/demo-parser.md), [replay-architecture](../replay/replay-architecture.md), [replay-performance](../replay/replay-performance.md), [csdm-video](../replay/csdm-video.md).

## Implemented (AI Coach phase 1 — deterministic analysis, in review)

Tasks T10–T17 in [TASKS](../coach/TASKS.md). No LLM yet.

- **Extended parse (T10):** `weapon_fire` (with shooter velocity), `player_hurt`, `player_blind`, `item_purchase`, bomb begin plant/defuse, `inferno_startburn`, `smokegrenade_expired`; economy props at the end of buy time; full-rate ticks for 3 s before every kill (victim and killer kept). Written to `data/matches/<id>/analysis.json`; replay blobs unchanged. `perf.analysisBytes` / `perf.replayBytes` record the sizes.
- **Map zones (T11):** first-draft callout polygons for Mirage and Anubis in `apps/api/app/maps/zones/` (radar pixel space), `zone_at(map, x, y)`, overlay images in `docs/coach/zones/`.
- **Contracts + storage (T12):** `Finding`, `RoundStats`, `SelectedMoment`, `PlayerSelectRequest` (Pydantic + TS); SQLite tables `match_players`, `findings`, `round_stats`, `moments`; routes `GET /matches/{id}/players/{pid}/findings|round-stats|moments`.
- **Player selection (T13):** `POST /matches/{id}/player` runs the detectors; failure returns to `awaiting_player` with an error and keeps the Radar.
- **Detectors D1–D10 (T14, T15)** in `apps/api/app/analysis/detectors/`, round stats and the code ranker (T16), finding summary templates in en/pl/nl (`apps/api/app/coach/templates/`).
- **Player picker and Studio coach UI (T41, T42, T44, most of T43):** at `awaiting_player` the processing page lists the ten players with K/D (arrow keys and Enter work), starts the analysis and opens the Studio when it completes. The Studio rail lists the code ranker's moments first and all rounds below; the timeline has a Coach lane (orange ▲ mistake, blue ● good play; findings at one spot share a marker); the Analysis tab shows the lead finding, the pick reason with finding citations that seek, the moment's findings, the player's round stats and all findings in the round. Screenshots from the synthetic demo: `docs/coach/screenshots/`.
- **Labelling (T17):** `python -m eval.label_tool label|agreement|score`, format in `data/labels/README.md`. No labels yet.

## Implemented (AI Coach phase 2 — tools, MCP, agent, in review)

Tasks T20–T27 in [TASKS](../coach/TASKS.md). Tested with a scripted model only; nothing has run on llama.cpp yet.

- **Tools (T20):** `apps/api/app/coach/tools.py`, all ten tools from plan §5, including `search_knowledge` over the knowledge index and `request_clip`, which queues a clip job (no recorder yet). Compact JSON, names and callouts instead of SteamIDs and coordinates, result sizes logged.
- **MCP server (T21):** `cs2-demo` (`app/coach/mcp_server.py`, official `mcp` SDK 2.x) run by `python -m cs2_demo_mcp` from `apps/mcp/` over stdio or streamable HTTP; resource `match://{id}/overview`, prompts `select_moments`, `explain_moment`, `answer_question`.
- **LLM client (T22):** `app/coach/llm_client.py`, OpenAI-compatible (tools, JSON schema, Qwen3 thinking switch, streaming), `MockLLMClient` for tests. Config `RR_LLM_ENABLED` (default off), `RR_LLM_BASE_URL`, `RR_LLM_MODEL`.
- **Agent (T23):** `app/coach/agent.py`, MCP client by default (`RR_COACH_TOOLS=mcp|inprocess`, `RR_MCP_URL`, `RR_MCP_COMMAND`), max 6 tool steps, match and player bound by code, JSONL traces in `data/traces/`.
- **Verifier (T24):** `app/coach/verify.py`: citations, numbers against evidence and round stats, cited facts, language (stopword score), moment picks; one repair, then en/pl/nl templates.
- **RAG v1 (T31, T32):** `app/rag/`, markdown in `data/knowledge/` split by `##` into `K..` passages, SQLite FTS5 plus optional dense vectors (`RR_EMBED_URL`, bge-m3) fused by RRF. Numbers from a cited passage pass the verifier.
- **Studio (T43, T45):** Analysis tab explanation for the picked moment or, on request, the round; Ask tab over SSE with the coach's lookups shown while it works; `[K..]` opens the passage; language setting en/pl/nl on the processing page and in the Analysis tab.
- **Jobs (T25–T27):** `app/coach/jobs.py`, prompts in `app/coach/prompts/*.v1.md`. Selection and explanations run in the pipeline when the model is on; on-demand round explanation and the Ask endpoint (SSE) work with or without it (templates when off).

## Implemented (prototype only — sample data)

Still in `prototype/analysis-studio.html` (reference): moment rail, Coach panel, gameplay PiP Flip, annotation overlays, Home patterns UI. Next.js Studio uses CSS mode swap (no Flip PiP yet).

## Partially implemented

- **Radar visuals:** Real Valve overview PNGs for Mirage and Anubis (`apps/web/public/maps/`); SVG silhouettes removed.
- **Map coverage:** `de_mirage` + `de_anubis` overview metadata + radar images; other Active Duty maps still lack verified transforms.
- **Gameplay recording:** stub mode verified in CI; real `csdm` requires Windows + CS2 + CS:DM on the host (`RR_CSDM_ENABLED=1`, `RR_CSDM_MODE=csdm`). Docker Linux API cannot record.
- **Fullscreen / dark theme / a11y polish:** prototype notes still apply where not re-done in Next.js.
- **Upload/processing UI shells:** work against real status API.

## Mocked / stubbed

- **Sample fixture match:** moments/coach/home patterns from `apps/api/data/fixtures/sample-match.json` — **no** real round replay blobs (`is_sample`; pipeline skips it; clips skipped).
- **Coach answers (legacy):** `POST /matches/{id}/coach` is still the scripted mock; the real path is `…/players/{pid}/ask`.
- **CS:DM stub clips:** tiny placeholder MP4 bytes when `RR_CSDM_MODE=stub` (API/UI plumbing, not a polished encode). Clips are per round; the coach's per-moment clip queue (T40) is not yet connected to the CS:DM worker.
- **LLM moment selection / explanations / Ask:** built (phase 2) but only exercised with a scripted model. With `RR_LLM_ENABLED` off, the code ranker's moments and the finding templates stand in. The Studio shows the explanation in the Analysis tab and answers in the Ask tab; answers built from templates say so.

## Implemented (AI Coach phase 3 — knowledge base, in review)

- **Knowledge base (T30):** `data/knowledge/` with Mirage (58 sections) and Anubis (49) notes on callouts, T and CT play, utility and rotations, plus 25 fundamentals sections tied to the detectors. One chunk per `##` section, frontmatter `map/side/topic/source/license/lang/review`, `Zones:` and `Detectors:` lines. First draft from general CS2 knowledge, not checked in-game. Liquipedia pages come from `data/knowledge/fetch_liquipedia.py` run locally (the cloud sessions cannot reach the site). Content test: `pytest tests/knowledge`. The index and `search_knowledge` (T31, T32) are built in the phase 2 PR.

## Implemented (doc 29 roadmap, in review on PR #22)

- **R00:** the verifier rejects tool names and tool-call markup written into the text (the leaked `search_knowledge "practice drill dry peek"` wrap-up), so the job repairs once, then falls back to templates.
- **R01:** `GET /system` checks llama-server and whether it serves `RR_LLM_MODEL`, the MCP tool list, CS Demo Manager, the knowledge index and the traces folder.
- **R03:** `GET /lab/traces` and `/lab/traces/{id}` read `data/traces/*.jsonl` for the Lab's Runs tab, behind `RR_LAB_ENABLED`.
- **R05:** MCP tools `list_matches` and `find_moments`, the `answer_across.v1` prompt and `POST /players/{pid}/ask` for the Coach page, with `[M2:F3]` citations checked by the verifier.
- **Web:** top bar with Home, Coach and Lab (flagged), a setup warning and a Settings link; `/coach` (Ask across matches, citations open the Studio at the finding via `?f=`), `/lab` (Runs table and run detail), `/settings` (System checks). `GET /players` and `GET /features` feed them.
- **Second batch (R04, R07–R18):** Studio Round and Notes tabs (a note's "Ask about this" explains the window around it), "Show a round where you did this well" under a mistake, clip download; Coach page Plan (code picks up to three repeated mistakes with a drill each, the model writes the note) and Knowledge (radar callout picker, flag as wrong, admin notes); Lab Labels (T17 files and blind picks with κ, precision and recall), Evaluation (per-model table from the traces, `compare_models` results, blind A/B) and Dataset (review and export, also `ml/finetune/build_dataset.py`); `/matches` with re-run that keeps the old review; `/progress` with detector counts per match and deaths per callout; Settings, Connect another app; review-ready notification. Where this differs from doc 29 is in its section 9.

## Planned next (AI Coach milestone, kicked off 26 Sep 2026)

Plan: [docs/coach/AI-COACH-PLAN.md](../coach/AI-COACH-PLAN.md). Tasks and status: [docs/coach/TASKS.md](../coach/TASKS.md).

1. Connect the coach clip queue (T40) to the merged CS:DM worker; harden it (retries, quotas).
2. Phase 1 follow-ups: run the real-demo tests, correct zone names on the overlays, label rounds and tune thresholds.
3. Run phase 2 on llama.cpp with Qwen3-14B (T02, T03) and a real match; measure latency; write the rest of the knowledge base (T30) and connect the CS:DM recorder to the clip queue (T40).
4. RAG (map knowledge + player memory), per-moment clips, en/pl/nl.
5. Fine-tuning (QLoRA), larger model on RTX Pro 6000, evaluation.

## Unknown / open product

- ~~Exact `cs2coach` finding schema~~ superseded: the `Finding` contract is defined in the coach plan §4.4.
- Whether win-probability, skill scorecard and pro comparisons remain in scope.
- How (or whether) to project world positions onto rendered clip frames.

## Contradictions

1. **Design direction.** Older `docs/DESIGN.md` (olive-dark) vs Analysis Studio light chrome — **owner must choose**; Studio tokens are the working direction.
2. **Architecture note vs code:** [replay-architecture](../replay/replay-architecture.md) mentions Zustand; web uses a React playback hook (`usePlaybackClock`) — same single-clock intent.
3. **Scope.** Earlier scope had win-probability / scorecard; Studio has none.

## Technical debt (monorepo)

- In-memory record cache alongside SQLite (fine for MVP; revisit multi-worker).
- Tick rate assumed 64 Hz; round indexing from freeze/end events needs ongoing FACEIT edge-case care.
- Prototype remains a large single HTML file if still used for Coach UX reference.

## Known issues

- **Phase 1 not checked on a real demo in the cloud session:** no demo is committed, so the demoparser2 field names for the new events (`blind_duration`, `assister_steamid`, `user_velocity_X`, …) and the analysis blob size are unverified until `tests/analysis/test_real_demo.py` runs locally.
- **Zones are a first draft** drawn from the overview images; names and borders need a pass by someone who knows the callouts. No height (z) separation yet, so stacked areas take the first matching zone.

- Mirage radar is silhouette, not official radar art.
- Sample match cannot drive Radar replay (empty `round_replays`).
- QA scripts under `prototype/qa/` target the prototype only; there are no browser tests for the Next.js studio yet.
- Real CS:DM recording not verified in the cloud session (CLI not installed); use stub mode or a Windows host with CS2.
