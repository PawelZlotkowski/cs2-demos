# API audit plan: versioning, grouping, naming (1 December 2026)

Scope: the Studio API in `apps/api` (`app/main.py` and the routers it includes). Out of scope: the local labeller's own FastAPI app (`app/annotation/server.py`, its own `/api/...` paths and clients, and an open branch), the hosted labeller's Next.js route handlers (`/api/labeler/*`) and the MCP server (in-process tools, no HTTP routes).

## What is wrong today

Measured on `coach/knowledge-ask`, 1 December 2026.

| # | Finding | Where | Effect |
|---|---|---|---|
| 1 | No tags on any router; 137 routes in one flat list in `/docs` | every `APIRouter()` | The "everything out of place" view |
| 2 | Routers split by history, not by domain. `/matches/*` lives in 4 files, `/lab/*` in 2, `/knowledge/*` in 3 | `api/routes.py` (674 lines), `api/roadmap.py` (bookmarks, plans, knowledge, maps, match list, lab labels), `api/account.py`, `api/lab.py` (system, features, players, traces) | Hard to find a route; file names say nothing |
| 3 | No API version. App version hard-coded `0.1.0` in `main.py`, separate from `pyproject.toml` | `main.py:34` | No way to make a breaking change safely |
| 4 | 84 of 137 routes have no `response_model`; 83 handlers are annotated `dict`, `Any` or a raw `Response`. Admin, account, sharing and lab shapes exist only as hand-written TypeScript types (`AdminUser`, `Invite`, `AuditItem`, `SharedReview`, …) with no Pydantic source | `admin/routes.py` (36), `api/account.py` (21), `api/roadmap.py` (11), … | Empty response schemas in `/docs`; TS types mirror nothing |
| 5 | Auto operation IDs like `get_match_matches__match_id__get` | FastAPI default | Unreadable docs anchors, unusable for client generation |
| 6 | Auth is invisible in OpenAPI: `guard` reads the cookie/bearer by hand, so `/docs` has no Authorize button or lock icons | `auth/deps.py` | Cannot try protected routes from `/docs` |
| 7 | Role rules are path-prefix strings (`/admin/`, `/lab/`, `/knowledge/notes`). Adding a `/v1` prefix silently turns them off | `auth/deps.py:38-47` | Security risk for the versioning step |
| 8 | `guard`'s docstring points to `tests/test_auth.py`, which does not exist. The ownership walk lives in `tests/coach/test_accounts.py`; nothing walked every route for sign-in or the admin/lab roles | `auth/deps.py:7` | A route could lose its sign-in or role check unnoticed |
| 9 | Naming: verbs and nouns mixed (`/explain` vs `/explanation`, `/rate`, `/flag`, `/signout`, `/unlink`), `ask-history` vs `asks`, `plan` vs `plans`, `wrapup`, `done-well`, positional `/lab/labels/{match_id}/{player_id}`, round clips under `/clips/{round_id}` next to moment clips under `/clips/{clip_id}`, `/matches/upload` instead of `POST /matches` | see the rename table | Guessing paths |
| 10 | Status codes: creates return 200 (invites, tokens, bookmarks, notes, share); upload returns 200 although processing is asynchronous | various | Docs and clients cannot rely on codes |
| 11 | Dead or legacy surface: `GET /matches/{id}/moments`, `GET /matches/{id}/moments/{moment_id}` and `POST /matches/{id}/coach` serve the mocked `services/coach.py` sample (AGENTS: tests only); the web client's `api.patterns()` calls `/users/me/patterns`, which has no route; `getMoments`, `getMoment`, `coach`, `health`, `getRound`, `getClip`, `getVersion` are never called | `api/routes.py:647-674`, `lib/api/client.ts` | Noise in docs; one client call 404s |
| 12 | Pagination differs per list (`EventsPage`, `TracePage`, `DatasetPage`, audit `{total, items}`); `/matches`, `/admin/users`, `/admin/matches` are unbounded | various | Inconsistent; lists grow with invited users |
| 13 | Streaming (`/ask`, `text/event-stream`) and file routes (`.mp4`, `.csv`, backup) are documented as JSON | `api/routes.py`, `admin/routes.py` | Wrong docs |

What is already right and stays: one shared `guard` on every router, `lifespan`, pydantic-settings, `CamelModel` camelCase aliases, docs off when accounts are on (`docs_enabled`), `{"detail": "..."}` errors, sync handlers on the thread pool, one web client file (`apps/web/src/lib/api/client.ts`) through the `/api` rewrite.

## Principles applied

1. **Version in the path, once.** One `APIRouter(prefix="/v1")` holds every domain router. `/` and `/health` stay unversioned for probes. The web keeps calling `/api/...`; the Next rewrite adds `/v1`, so a future `/v2` is a one-line change there.
2. **One router per domain, one tag per router.** File name = tag = URL root.
3. **Nouns for resources, plural collections, kebab-case.** Verbs only for actions that are not CRUD (`retry`, `cancel`, `reprocess`, `export`, `restore`), always `POST`.
4. **Every route typed.** `response_model` (or `-> Model`), the right `status_code` (201 create, 202 accepted, 204 empty), documented error responses, documented media types for streams and files.
5. **Authorisation by dependency, not by path string.** Role checks move to router- or route-level `Depends(require_role(...))`; `guard` keeps sign-in, token scope and match ownership.
6. **The OpenAPI file is the API document.** A committed snapshot and a test make every API change visible in review; no hand-written endpoint list to drift.
7. **Breaking changes only behind a version.** After `/v1` ships, a breaking change means `/v2` for the affected router and `deprecated=True` on the old route.

## Target grouping

| Tag (docs order) | File in `app/api/v1/` | URL roots | From today |
|---|---|---|---|
| System | `system.py` | `/health` (root), `/v1/system`, `/v1/features`, `/v1/analysis-policy` | `routes.py`, `lab.py` |
| Auth | `auth/routes.py` (stays, Accounts owns it) | `/v1/auth/*` | unchanged file |
| Me | `auth/routes.py` + `me.py` | `/v1/users/me/*` | `auth/routes.py`, `account.py` |
| Matches | `matches.py` | `/v1/matches`, `/{id}`, status, player, retry, rerun, versions, share, feedback, progress, bookmarks | `routes.py`, `roadmap.py`, `account.py` |
| Replay | `replay.py` | `/v1/matches/{id}/rounds…`, `/events` | `routes.py` |
| Clips | `clips.py` | round clips, moment clips, `.mp4` | `routes.py` |
| Analysis | `analysis.py` | `/v1/matches/{id}/players/{pid}/findings`, `round-stats`, `moments`, `good-examples` | `routes.py`, `roadmap.py` |
| Review | `review.py` | `…/explanation`, `…/review/summary`, `…/review/wrap-up` | `routes.py`, `roadmap.py` |
| Coach | `coach.py` | the three `ask` streams, plans, asks history | `routes.py`, `roadmap.py`, `account.py` |
| Players | `players.py` | `/v1/players`, `/{pid}/progress` | `lab.py`, `roadmap.py` |
| Knowledge | `knowledge.py` | `/v1/knowledge…`, `/v1/maps/{map}/zones` | `routes.py`, `roadmap.py` |
| Sharing | `sharing.py` | `/v1/shared/{token}/*` | `account.py` |
| Lab | `lab.py` | `/v1/lab/*` | `lab.py`, `roadmap.py` |
| Admin | `admin/routes.py` (stays) | `/v1/admin/*` | unchanged file |

Shared helpers now copied between files (`_match`, `_require_analysis`, `_analysed`, `_on_gpu`) move to `app/api/v1/deps.py`. Services and repositories stay as they are.

## Rename table

Only routes whose name misleads or breaks a pattern. Everything else keeps its path under `/v1`.

| Today | After | Why |
|---|---|---|
| `POST /matches/upload` | `POST /v1/matches` → 202 | Create on the collection; processing is asynchronous |
| `GET /matches/{id}/clips/{round_id}` | `GET /v1/matches/{id}/rounds/{round_id}/clip` | Round clip is part of the round; frees `/clips/{id}` for clip IDs |
| `GET /matches/{id}/clips/{round_id}.mp4` | `GET /v1/matches/{id}/rounds/{round_id}/clip.mp4` | Same |
| `GET /matches/{id}/ask-history` | `GET /v1/matches/{id}/asks` | Matches `/users/me/asks` |
| `GET /players/{pid}/ask-history` | `GET /v1/players/{pid}/asks` | Same |
| `POST …/rounds/{round_no}/explain` | `POST …/rounds/{round_no}/explanation` | Same noun as the `GET …/moments/{id}/explanation` |
| `POST …/bookmarks/{bid}/explain` | `POST …/bookmarks/{bid}/explanation` | Same |
| `GET …/review/wrapup` | `GET …/review/wrap-up` | kebab-case |
| `GET …/findings/{fid}/done-well` | `GET …/findings/{fid}/good-examples` | Matches the `GoodExamples` model |
| `GET /players/{pid}/plans` | `GET /v1/players/{pid}/plan/history` | `plan` vs `plans` read as typos |
| `PUT /players/{pid}/plan/{detector}` | `PUT /v1/players/{pid}/plan/items/{detector}` | Says what is being ticked |
| `POST /knowledge/{id}/flag` | `POST /v1/knowledge/{id}/flags` → 201 | Noun; admin side is already `/admin/knowledge/flags` |
| `GET /lab/labels/{match_id}/{player_id}` | `GET /v1/lab/matches/{match_id}/players/{player_id}/labels` | Positional segments; keeps `match_id` in the path so `guard`'s ownership check still runs |
| `GET /lab/picks/{match_id}/{player_id}` | `GET /v1/lab/matches/{match_id}/players/{player_id}/picks` | Same |
| `POST /lab/eval/rate` | `POST /v1/lab/eval/ratings` → 201 | Noun |
| `POST /auth/reset` | `POST /v1/auth/password-reset` | Says what it resets |
| `POST /users/me/steam/unlink` | `DELETE /v1/users/me/steam` | It removes the link |
| `POST /admin/users/{id}/signout` | `DELETE /v1/admin/users/{id}/sessions` | Ends all of that user's sessions |
| `POST /admin/users/{id}/reset` | `POST /v1/admin/users/{id}/reset-code` → 201 | It issues a code |
| `POST /admin/restore` | `POST /v1/admin/backup/restore` | Pairs with `GET /admin/backup` |

Removed: `GET /matches/{id}/moments`, `GET /matches/{id}/moments/{moment_id}`, `POST /matches/{id}/coach` (mock surface) with their tests, and the dead client methods listed in finding 11 (plus `Pattern`/`PatternsResponse` if nothing else uses them). Parameters that look alike get descriptions: `round_id` (replay round key) vs `round_no` (round number).

## Phases

Each phase ends with `pytest`, `npm run typecheck` and `npm run build` green. Phases 1–3 change no URL, so they are safe during the invite week.

### Phase 1: docs without URL changes (about half a day) — done 1 December

Landed as listed below, plus `deprecated=True` on the three mock routes. Router-level 404 responses moved to phase 2, where each route gets its own `responses`. FastAPI 0.141 keeps included routers nested (`app.routes` no longer lists their routes), so tags are set on each router's own routes in `main.py` (`app/api/docs.py: tag_for`, deleted in phase 3) and the `/v1` router in phase 4 should be checked against the snapshot the same way. View the docs locally with the `api-docs` entry in `.claude/launch.json` (port 8792, accounts off, data in `.local/api-docs-data`).

- `openapi_tags` in `main.py` with one-line descriptions, in the order above; `tags=[...]` on every router.
- `generate_unique_id_function` using the route's function name; rename the few handlers whose names clash or mislead (FastAPI warns on duplicates).
- `swagger_ui_parameters={"docExpansion": "none", "filter": True}` so groups start folded with a search box.
- Declare the session cookie (`APIKeyCookie("rr_session", auto_error=False)`) and bearer token (`HTTPBearer(auto_error=False)`) inside `guard`, so `/docs` gets the Authorize button and lock icons. `guard`'s behaviour does not change.
- `responses=` for 401/403/404 at router level with an `ErrorDetail {detail: str}` model; `text/event-stream` on the three ask routes; `video/mp4`, `text/csv` and the backup type on file routes.
- `version=importlib.metadata.version("round-reviewer-api")` instead of the literal.
- Commit `apps/api/openapi.json` and a test that compares `app.openapi()` with it (regenerate with one documented command). From here every API change shows in the diff.
- Add the missing route-walking auth test: every route except the public ones answers 401 without a session; every `/admin` route answers 403 for a plain user; every `/lab` route 403 for a plain user.

### Phase 2: typed responses and status codes (about a day) — done 1 December, without paging

The real gap was 48 routes whose model was inferred as a bare `dict` (the 84 above counted decorators). They now use models in `app/models/admin.py`, `account.py` and `lab.py`, checked key by key against what each handler returned before; the only wire changes are `usedByName: null` on new invites and `userName: null` on new tokens. Every JSON 2xx response now names a schema except `/`. 201 on register, invites, tokens, share links, bookmarks, knowledge notes and new plans; 202 on upload, player choice, retry, rerun, reprocess and clip retry. 404 is documented on every route with a path parameter. `test_every_read_answers_without_a_server_error` GETs every route as the admin, so a model that stops fitting its data fails in tests. **Deferred to phase 4:** `Page[T]`, because it changes response shapes and the web pages would need "load more". The TypeScript types in `contracts/index.ts` are left as they are: where they differ (extra fields the API sends, optional fields it always sends) they are looser than the API, which is harmless; tighten them when that file's other work has landed.

- Pydantic models (camelCase via `CamelModel`) for the 84 untyped routes, starting from the TypeScript types that already describe them: admin (overview, users, invites, matches, jobs, settings, knowledge, study, storage, security, tokens, audit), account (versions, share, feedback, progress, asks), sharing, lab. Then point `contracts/index.ts` at them per the existing rule (Pydantic first, then TypeScript).
- Status codes: 201 for creates, 202 for upload/retry/rerun/reprocess, 204 where the body is empty.
- One generic `Page[T]` (`items`, `total`, `limit`, `offset`) for lists that grow: `/matches`, `/admin/users`, `/admin/matches`, `/admin/audit`; existing page models keep their fields. Query limits with `ge`/`le`.
- The snapshot diff is the review artefact for this phase.

### Phase 3: move files by domain (about half a day) — done 1 December

The four files became twelve routers in `app/api/v1/` (handlers moved unchanged, by script), with `tags=` on each router; `app/auth/routes.py` has a second router for `/users/me/*` (Account). The identical `_match`, `_analysed` and `_require_analysis` became `match_record` and `require_analysis` in `deps.py`, with `replay_ready`, `shares_on` and `require_lab`. Roles are dependencies: `require_admin` on the admin router, `require_role("admin", "labeller")` plus the Lab switch on the Lab router, `require_admin` on `POST /lab/dataset/export` and `POST /knowledge/notes`; `ROLE_RULES` and the path-based tagging are gone. One order change: on an admin or Lab route that names someone else's match, a player now gets 404 (ownership, checked by `guard` first) instead of 403; both refuse. The OpenAPI equals the phase 2 snapshot except for path order. Not done: turning `match_record`/`require_analysis` into `Depends` parameters, which would touch about 40 handler signatures for no change in behaviour or docs.

- Create `app/api/v1/` with the files in the grouping table; move handlers unchanged; move shared helpers to `deps.py` (as FastAPI dependencies where they guard a path parameter, e.g. "analysed player").
- Move role checks into dependencies: `require_role("admin")` on the admin router, `require_role("admin", "labeller")` on the lab router, admin-only on `POST /lab/dataset/export` and `POST /knowledge/notes`. Delete `ROLE_RULES`. The phase 1 auth test proves nothing opened up.
- Acceptance: the OpenAPI snapshot is byte-identical except tags; every test passes unchanged.

### Phase 4: `/v1`, renames and removals (about a day, one breaking cut) — done 1 December, without paging

Every Studio route is under `/v1` (`app/api/v1/PREFIX`, one `prefix=` on each include); `/` and `/health` are root routes without `guard`, and `guard` strips the prefix before its public-path check. The rename table is applied in the API, `client.ts` and the tests, except two status codes kept at 204 because those routes return no body (knowledge flags, eval ratings). The three mock routes and eight unused client methods are gone; `services/coach.py` keeps a direct test. The web's upload proxy keeps its own path `/api/matches/upload` (a route handler there cannot share `/api/matches` with the rewritten list) and forwards to `POST /v1/matches`. `tools/check_local_demos.py` needed nothing (it goes through the web's `/api`); `tools/local_app.py` checks the web through `/api/features`. Checked live: a `next dev` on the new API, every `/api/*` call on the matches page answering 200 through the rewrite, and `next build`. **Paging, added the same day (before `/v1` shipped, so it stays in `v1`):** `GET /v1/matches` (48 by default, `?map=`), `/v1/admin/users` and `/v1/admin/matches` (50, `?owner=`) and `/v1/admin/audit` (100) return `Page[T]` (`items`, `total`, `limit`, `offset`; at most 200, audit 500). The map and owner filters moved to the server so they see every row. The Studio library loads more with "Show more matches" and shows the status counts only once every match is loaded (until then, the total); the admin tables share one `Pager`. Shortcuts noted in code: the match lists build every row and then slice, and the admin owner picker and the Lab's match picker ask for the first 200.

- `api_v1 = APIRouter(prefix="/v1")`, include the domain routers, `app.include_router(api_v1, dependencies=[Depends(guard)])`; `/` and `/health` stay at the root.
- `guard`: strip the API prefix before `is_public` (public paths become `/v1/auth/…`, `/v1/shared/…`, `/v1/features`, `/health`, `/`).
- Web: `next.config.ts` rewrite to `${API}/v1/:path*`; server-side base in `client.ts` and the upload proxy in `app/api/matches/upload/route.ts` get `/v1`; apply the rename table in `client.ts` (the only file that holds paths) and remove dead methods.
- Tests: `TestClient(app, base_url="http://testserver/v1")` in the 16 files that build a client, then the renamed paths.
- Callers outside the web: `tools/local_app.py` web health check, `tools/check_local_demos.py` (relative paths on an API base URL), `compose.yaml` health check (stays `/health`), current-state docs that quote paths (`handoff/18-CURRENT-STATE.md`, `replay/replay-architecture.md`, `replay/csdm-video.md`, `RUN-LOCALLY.md`). Historical logs keep their old paths.
- Write the versioning and deprecation rule (principle 7) into `docs/handoff/16-DATA-CONTRACTS.md`.

### Follow-up audit — 1 December

A second audit found 20 issues ([fix run](API-FIX-RUN-2026-12-01.md)). For the 9 December school demo (local only, one presenter) only finding 19 was fixed: a Coach page answer is no longer thrown away when another match finishes analysing while it is written. The rest is recorded there and not planned.

## Risks and decisions

- **Timing.** Invited users are due by 6 December. Phases 1–3 change no URL and can land before. Phase 4 changes every URL; users only reach the API through the web app, which ships with it, so the risk is our own regressions, not theirs. Recommended: phase 4 after the invite date, on its own branch.
- **Uncommitted work.** `coach/knowledge-ask` has uncommitted changes in `contracts.py`, `contracts/index.ts`, `coach/tools.py` and the Studio page. Phases 2 and 4 touch the contracts and the client, so start them once that work has landed.
- **Hard cut vs aliases.** All known callers are in this repo, so the plan drops the unversioned paths at once. Anyone holding an admin-issued API token with a personal script would need to add `/v1`; keeping the old paths as `deprecated=True` aliases for one release is the alternative.
- **Not planned:** generating the TypeScript client from OpenAPI (new tooling; possible later once phase 2 makes the schema complete), response envelopes, HATEOAS links, rate-limit changes, CORS tightening (the browser goes through the same-origin rewrite; worth a separate look).
