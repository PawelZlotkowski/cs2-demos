# Round Reviewer

For the standalone Windows labeller, use the **`codex/labeller-recording`** branch
and [installation and reviewer instructions](docs/LABELER-SETUP.md). Import your own
Ancient/Anubis demo, choose a player, record the proposed moments, then assess the
selection, individual signals and player decisions. [Polish quick start](docs/LABELER-FRIEND-INSTRUCTIONS.txt).

**Use this folder for ongoing work:** `C:\Users\pawel\Documents\cs2-demos-studio`.

A browser Studio for reviewing CS2 demos with radar replay, selected moments, recorded clips and an evidence-based coach. Pawel and Aleksander are building it for their university project: first defence **17 November 2026**, final invited-user product and submission **6 December 2026**.

**6 December status (submission):** the app works end to end on one PC: upload, player choice, parse, detectors, six selected moments, player-view clips, checked explanations in English and Polish, Ask and a Coach page across matches. It combines a self-hosted LLM (Gemma 4 26B-A4B on llama.cpp), an agent with tool calling, our own MCP server (`apps/mcp`, 13 tools), hybrid RAG (`apps/api/app/rag`, 338 passages) and a verifier that rejects any claim the demo data does not back. QLoRA fine-tuning and the user study were dropped. Evaluation: `eval/run_comparison.py` (model comparison and blind-rating sheet), `eval/knowledge/run_retrieval.py` (retrieval); results are written to `eval/results/`, which git ignores. Older notes below and under `docs/` are kept as history.

## Start here

1. [Current delivery plan](docs/planning/FINAL-DELIVERY-PLAN.md) — scope, priorities, dates, owners and acceptance criteria.
2. [Consolidation record](docs/consolidation/README.md) — what was kept, excluded and still needs integration.
3. [Phase 1 integration checklist](integration/phase1/README.md) — safeguards to reconcile with existing accounts and contracts.
4. [Local V1 runbook](docs/LOCAL-V1-RUNBOOK.md) — start on this PC, parser rules, recording checks and the immediate tasks for both students.

## Where to work

| Folder | Contents |
|---|---|
| `apps/web/` | Next.js browser Studio, accounts and admin UI |
| `apps/api/` | FastAPI, parsing, analysis, coach, RAG, accounts and storage |
| `apps/mcp/` | MCP entry point using the application's tools |
| `apps/tracker/` | Existing task board; older T/A task IDs are not the current delivery backlog |
| `eval/`, `ml/` | Evaluation, labelling and fine-tuning utilities |
| `data/knowledge/`, `data/labels/` | Knowledge sources, label formats and fixtures |
| `docker/`, `compose.yaml` | Existing development containers |
| `docs/planning/` | Current delivery, hosting, recording/training and UI plans |
| `docs/university/` | The original supplied Word proposal |
| `docs/consolidation/` | Source revisions, hashes, import manifest and verification |
| `docs/reference/phase1/` | Historical audits, validation reports, research and skill drafts |
| `docs/replay/`, `docs/coach/`, `docs/handoff/` | Existing technical documentation; current planning overrides older decisions |
| `integration/phase1/` | Five reviewable patch sets; reference material, not a second runnable app |
| `prototype/` | Saved Tactical Lens study and original Studio reference; design paused |
| `tools/` | Development and consolidation utilities |

## Current product boundaries

- Browser Studio; no floating desktop or native-app shell.
- Ancient and Anubis; English and Polish. Map scope changed by Pawel on 25 October. Legacy Mirage fixtures remain for regression checks.
- Cloud API and parsing shared by both students; local inference and Windows recording on Pawel's RTX 5080 PC.
- Invited users by 6 December; unrestricted public access later.
- About $30 total for optional rented-GPU experiments, separate from CPU hosting.

## Run locally

From this folder in PowerShell, run `./start-local.ps1 -Check`, then `./start-local.ps1`. Open `http://127.0.0.1:3003`. This uses the installed Python/Node dependencies and stores local data in ignored `.local/`. A plain start runs the full app, including the local model and CS2 recording, and starts the model server and recorder database if they are down. `./stop-local.ps1` stops this checkout's processes, configured models and containers; shared Windows services stay running. Preview with `./stop-local.ps1 -WhatIf`; see the [runbook](docs/LOCAL-V1-RUNBOOK.md).

## Existing Docker baseline

With Docker Desktop running, use `docker compose up --build` from this folder. Web: `http://localhost:3000`. API: `http://localhost:8000`.

For local Python/Node setup, model configuration, recording prerequisites and checks, use [RUN-LOCALLY](docs/RUN-LOCALLY.md). Use disposable data directories for tests. Cloud/invited-user readiness still requires domain integration and the delivery plan's release gates.

## Ownership

**Pawel:** the application: API/parser, detectors, MCP server and tools, agent, RAG, verifier, recording, Studio and the evaluation runners.

**Aleksander:** clip reviews with written notes (they changed the detectors and prompts and are the few-shot examples) and blind ratings of the model answers.

**Both:** blind ratings and the defence. This differs from the split planned in the proposal.

Use one authoritative backlog: [FINAL-DELIVERY-PLAN](docs/planning/FINAL-DELIVERY-PLAN.md). The integration checklist expands existing RR tasks rather than creating a competing schedule.

The other source folders remain intact as recovery copies. Work here going forward. No originals, demos, credentials or runtime databases were deleted or relocated; no commits or pushes were made.
