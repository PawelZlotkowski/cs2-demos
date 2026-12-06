# Branches

Since the 6 December 2026 submission Round Reviewer has two branches. Historical experiments are kept as tags.

| Branch | Purpose |
|---|---|
| `main` | The submitted application: Studio, API, coach, MCP server, RAG and evaluation. GitHub default. The tracker and the hosted clip labeller on Vercel deploy from it. |
| `codex/labeller-recording` | The standalone Windows labeller (recording, grouped review, transfer and launcher). Its detector and verifier files differ from `main`, so it has not been merged; see [docs/LABELER-SETUP.md](docs/LABELER-SETUP.md). |

`dev` and `coach/knowledge-ask` were merged into `main` on 6 December 2026 (PR #30) and removed. Every commit they held is in `main`.

## Historical tags

These tags preserve the exact commits of historical work outside the retained branch histories:

| Tag | Saved branch | Commit |
|---|---|---|
| `archive/2026-11-20/coach-ui-stash` | `archive/coach-ui-stash` | `aa2cd35` |
| `archive/2026-11-20/phase1-source-snapshot` | `archive/phase1-source-snapshot` | `0365f18` |
| `archive/2026-11-20/product-review` | `docs/product-review` | `d55cdd0` |
| `archive/2026-11-20/floating-accounts` | `experiment/floating-accounts` | `e4609f9` |
| `archive/2026-11-20/floating-backend` | `experiment/floating-backend` | `10ecaf8` |
| `archive/2026-11-20/floating-desktop` | `experiment/floating-desktop` | `177be63` |

The floating desktop was not chosen for delivery. Phase 1 remains historical source/reference material. The older `development`, `integration/studio`, `feature/*`, `docs/delivery-plan` and `design/*` branches are all reachable through `main`.

## Branch policy

- Start a task branch from `main` and return it through a pull request. Remove it once merged; keep useful abandoned work as an archive tag first.
- Do not delete or rename a branch checked out in an active worktree, or the head branch of an open pull request (renaming closes the PR).
- Commit and push only when the owner asks.

Raw demos, clips, models, runtime databases, credentials, university originals and real-player fixtures stay outside the public repository.
