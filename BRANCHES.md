# Branches

Round Reviewer keeps four working branches after the 1 December 2026 cleanup. Historical experiments are preserved as tags; old branches whose commits are already contained in retained history have been removed.

| Branch | Purpose |
|---|---|
| `main` | GitHub default and the reviewed shared baseline. The existing GitHub-linked tracker deployment uses this line. Current Studio work has not yet been integrated here. |
| `dev` | Integration branch for Studio work: the earlier Studio integration, the Porcelain design direction, detector policy and labeller queue work. Task branches start here and come back through pull requests. |
| `coach/knowledge-ask` | Current work in `C:/Users/pawel/Documents/cs2-demos-studio`: coach knowledge base, hybrid search, how-to answers, the Ask panel and Coach page. Open as PR #30 into `dev`. |
| `codex/labeller-recording` | Labeller recording, grouped review, transfer and launcher work, with `dev` merged in. Checked out as a separate local worktree at `.local/git-labeller-branch`. |

## Where current work happens

Use the canonical `cs2-demos-studio` folder for ongoing application work. Its current checkout is `coach/knowledge-ask`; start with `AGENTS.md`, `README.md`, `docs/planning/FINAL-DELIVERY-PLAN.md` and `docs/LOCAL-V1-RUNBOOK.md` there. Porcelain is the chosen design direction, resumed on 15 November.

The committed history is:

```text
main (older baseline)
  └─ dev
       ├─ coach/knowledge-ask
       └─ codex/labeller-recording
```

`dev` contains everything `main` had before this guide was added. The canonical folder has additional uncommitted changes. Do not replace its contents with another branch or assume a fresh clone contains those changes.

`main` remains the older baseline. Neither cleanup merged application code, promoted a release, or changed the default branch. Its branch-guide updates are documentation only.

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

The floating desktop was not chosen for delivery. Phase 1 remains historical source/reference material; its useful safeguards still require domain-by-domain integration. The product-review tag preserves `docs/PRODUCT-REVIEW.md`, which was not integrated into the current Studio branches.

The old `development`, `integration/studio`, `feature/*`, `docs/delivery-plan`, `design/match-room-prototype`, `design/porcelain-ui` (removed 1 December) and the merged design/model/run-guide/test archive branch tips remain reachable through `dev`. They did not need separate archive tags.

PRs #26 and #28 were closed as superseded because their work is already in the retained Studio history. PRs #27 and #29 were closed for the rejected floating desktop direction. None was merged into its original target as part of cleanup.

## Branch policy

- Keep `main` as the reviewed shared baseline. Integrate the validated current Studio in a separate task.
- Start task branches from `dev` and return them through a pull request into `dev`. Keep them only while their work is active or awaiting integration. Use the `codex/` prefix for new Codex task branches unless the owner specifies another name.
- GitHub automatically deletes merged PR branches. Keep useful abandoned work as archive tags before removing its branch name.
- Do not delete or rename a branch checked out in an active worktree, or the head branch of an open pull request (renaming closes the PR).
- The repository's no-commit/no-push rule still applies unless the owner explicitly authorises the action.

Raw demos, clips, models, runtime databases, credentials, university originals and real-player fixtures remain outside the public repository.
