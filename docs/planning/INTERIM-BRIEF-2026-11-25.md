# Round Reviewer — interim presentation brief, Wednesday 25 November 2026

Written on the evening of 24 November for Paweł (and Aleksander) to prepare the interim presentation to the teachers. It compares **the university proposal** ("Project proposal: an AI coach for CS2 demos") with the application as it is tonight, and explains every part in words you can say out loud.

Everything below was re-checked on 24 November: the code, the stored reviews, the coach traces, the label files, and fresh test runs. Where this brief disagrees with an older document, this brief wins:

- [Defence guide, 23 Nov](DEFENCE-GUIDE-2026-11-25.md) — still the best list of questions and the full gap analysis; parts of its "still open" list are now closed (section 4.3).
- [Run sheet, updated 24 Nov](WEDNESDAY-RUN-SHEET-2026-11-25.md) — how to start the demo, the minute-by-minute script for the real format (**10 minutes: 5 to present, 5 for questions**) and the fallbacks. Follow it for the day itself.
- [Course map](GENAI-COURSE-MAP-2026-11-25.md) — every topic of the Generative AI course (transformers, diffusion, GenAI in practice, RAG, agents, MCP, spec-driven development, fine-tuning): the theory, how we use it and the questions to expect.
- [Improvement plan, 22 Nov](IMPROVEMENT-PLAN-2026-11-22.md) — the calendar to 6 December.
- [Notes-to-coach plan, 24 Nov](../coach/NOTES-TO-COACH-PLAN-2026-11-24.md) — today's plan built from Aleksander's notes.

The repository is public: this file contains no player names, Steam IDs, match IDs or network addresses. Keep it that way.

---

## 0 The one-minute version

If you only remember one paragraph, remember this:

> We built a coach that reviews a Counter-Strike 2 match for one chosen player. **Code decides what happened; the model decides what matters and explains it.** Our Python detectors turn the demo into findings with IDs and numbers. A language model running on our own RTX 5080 picks three mistakes and three good plays, explains each one, and answers follow-up questions. It can only reach the match through tools on our own MCP server, and a checker reads every answer before the player sees it. The whole loop works today, end to end, on one gaming PC. What is still missing is the evidence: the formal evaluation, the fine-tuning, and parts of the retrieval.

Status against the proposal, in one line each:

| Area of the proposal | Status tonight |
|---|---|
| Product flow (upload → player → analysis → moments → clips → explanation → Ask) | **Done** and working end to end |
| Self-hosted LLM, agent with tool calling, MCP | **Done**, used by default |
| Verifier (citations, numbers, language, one repair, template) | **Done**, but it does not check meaning (we have tests that prove the limits) |
| RAG | **Partial**: keyword search works; the dense half is written but switched off; Ancient has no map notes |
| QLoRA fine-tuning | **Missing**: only the training-data exporter exists |
| Data: ~100 matches, split by match | **Done**: 146 match groups, 100 / 26 / 20, sealed test set |
| Hand labels | **Started**: 137 clip reviews by Aleksander, already used to change three detectors |
| Evaluation plan (7 measurements) | **Mostly missing**: detector precision exists; the rest is planned |
| Scope | Changed on purpose: Ancient instead of Mirage, no Dutch, a different default model (section 3.9) |

---

## 1 The project in plain words

**The problem.** A CS2 demo file records the whole match 64 times per second ("ticks"): every position, view angle, shot, grenade and kill. Players are told to "watch your demos", but a match has about 24 rounds and hundreds of events, and nobody knows what to look for. Stats sites give K/D and ADR, which say *that* you played badly, not *why* you lost a round.

**The question.** Can a model that runs on one gaming PC watch a match for you, pick the handful of moments worth your time, and explain them like a coach, **without making things up**?

**The user.** An amateur or semi-competitive player (Premier or FACEIT) with no coach.

**The design rule** (say this early, and repeat it): *code decides what happened, the model decides what matters and explains it.* The model never reads raw coordinates and never invents a number. Anything it says about the match must come from a finding or a stat produced by our code, cited by its ID. Why: a 14–26B model is good at language and judgement but unreliable at arithmetic over thousands of ticks, and wrong coaching ("your teammate was 5 m away" when he was 30 m away) is worse than none.

**Why generative AI is really needed.** Finding "you died and nobody traded you" is easy with plain code. The hard part is judging which of 20–40 findings matter, linking them to map knowledge and teammates, and saying it in words a player understands, in English or Polish. Our own labels now prove this point: most of what a human rejected was not a wrong *event* but a wrong *judgement* (section 5.2).

---

## 2 How one review works, step by step

This is the main path. Each of you should be able to walk it with the code open.

### Step 1 — Upload

- **What happens:** the player uploads a `.dem` or compressed `.dem.zst` file. The file is streamed to disk, its first bytes are checked, and zstd is decompressed as a stream with a size cap, so a crafted file cannot fill the disk.
- **Where:** [`api/routes.py`](../../apps/api/app/api/routes.py) `upload_match`, [`processing/decompress.py`](../../apps/api/app/processing/decompress.py).
- **Say:** "We never trust the upload: size, format and output are all capped."

### Step 2 — Read the roster first, then the player chooses

- **What happens:** only the player list is read (status `awaiting_player`). The player picks **one** player, a **focus** (for example Utility, Teamwork, Overall) and a **language** (English or Polish). Only then does the expensive full parse start. The radar already works at this point.
- **Where:** `inspect_demo_roster` in [`processing/parse_demo.py`](../../apps/api/app/processing/parse_demo.py), [`PlayerPicker.tsx`](../../apps/web/src/components/processing/PlayerPicker.tsx).
- **Say:** "The proposal said 'pick a player'. We moved the choice before the full parse, so we only spend GPU and CPU time on the player who asked."

### Step 3 — Parse and normalise

- **What happens:** [demoparser2](https://github.com/LaihoE/demoparser) (an open-source Rust parser with a Python interface) reads ticks, events and player properties. Our code turns this into rounds, positions sampled 8 times per second for the radar, kills, grenades, flashes and economy. It drops the knife round, warm-up and restart rows, and the half-time marker.
- **Where:** [`parse_demo.py`](../../apps/api/app/processing/parse_demo.py), [`normalize.py`](../../apps/api/app/processing/normalize.py), [`pipeline.py`](../../apps/api/app/processing/pipeline.py).
- **Processing states:** `uploaded → decompressing → decompressed → parsing → normalizing → awaiting_player → detecting → complete | failed`. Since 23 Nov a failed match has a **Retry** button.
- **Real-world story worth telling:** on 23 Nov a FACEIT demo from the newest CS2 update (1.42.0.0) failed to parse. The cause was an outdated parser version (0.42.0) that could read the roster but not the events. We upgraded to 0.42.2, pinned it, and the demo then parsed into 23 rounds with 186 flash events. It shows the pipeline is tested on real, fresh demos, not only on fixtures.

### Step 4 — Callout zones

- **What happens:** a hand-drawn polygon per callout turns x, y into a name like "A main" (a point-in-polygon test).
- **Where:** [`maps/zones/`](../../apps/api/app/maps/zones/) — `de_anubis.json`, `de_mirage.json`, and **since 23 Nov `de_ancient.json` with 20 zones**. On our Ancient match 99.5 % of player positions fall inside a zone.
- **Say:** "Without zones the coach can only say 'an unnamed area'. That was true for Ancient until yesterday."

### Step 5 — Detectors produce findings

- **What happens:** plain Python rules run over the parsed match for the chosen player. Each rule emits **findings**: an ID like `F12`, round, time, zone, a severity, a sentence template, and an `evidence` dictionary of numbers (for example the distance to the nearest teammate in metres and the 5-second trade window). It also computes **round stats** (kills, deaths, damage per round).
- **The ten detectors from the proposal all exist:** untraded deaths, shooting while moving, unused utility at death, dry peeks, team flashes, opening duels, economy mistakes, late rotations, repeated death spots and good plays (trades, entries, multi-kills, clutches, utility damage). See [`analysis/detectors/`](../../apps/api/app/analysis/detectors/).
- **Six are switched on** in the delivery profile `local-v1` ([`analysis/policy.py`](../../apps/api/app/analysis/policy.py)): untraded death, shot while moving, unused utility, team flash, opening duel, good plays. The other four stay in the research profile until they are labelled.
- **Three kinds of finding:** `mistake` (unused utility, team flash), `good` (good plays) and `context` (untraded death, shot while moving, opening duel). A context finding can be part of a moment but is never presented as a proven mistake. This split came from the labels (section 5.2).
- **Versioned policy:** the rules have a version so every stored review says which rules made it: v1.0 (what Aleksander first labelled), v1.1 (20 Nov), v1.2 (23 Nov), **v1.3 (24 Nov, today)**.
- **Say:** "Detectors find *candidates*, not verdicts. The policy text in the app literally says: candidate moments for review, not proven mistakes."

### Step 6 — Choosing the six moments

- **Code first, the ranker:** groups findings that are close in time, scores each group by its highest severity plus a little per extra finding, then takes **3 mistakes and 3 good plays**, at least 10 s apart, at most 2 of one type. Since today a trade, multi-kill or clutch has a **time span**, and the moment window covers the whole span ([`analysis/ranker.py`](../../apps/api/app/analysis/ranker.py)).
- **Then the model:** one call with a JSON schema (the model must answer in a fixed structure), with the findings and stats as input. The answer is checked (`verify_moments`): IDs must exist, the 3 + 3 rule must hold. If it fails, one repair attempt; if that fails too, the ranker's picks are used.
- **The ranker is two things at once:** the fallback when the model fails, and the **no-LLM baseline** the proposal asked for.
- **Be precise if asked:** moment selection is a single constrained call, not the tool loop. The tool loop is used for explanations and Ask.

### Step 7 — Player-view clips

- **What happens:** [CS Demo Manager](https://cs-demo-manager.com/) drives the real game (through HLAE) and records each chosen moment from the player's own eyes. Every frame is decoded afterwards to check the clip is intact; audio is re-encoded to AAC so Safari plays it.
- **Where:** [`processing/video_clips.py`](../../apps/api/app/processing/video_clips.py), [`processing/moment_clips.py`](../../apps/api/app/processing/moment_clips.py).
- **Why clips are recorded in advance:** CS2 and the model cannot share 16 GB of video memory at full size.
- **New today:** a clip may now run up to 3 s past the round end, so a kill that ends the round shows its aftermath (never past the next round's start).

### Step 8 — The explanation, written by the agent

- **What happens:** for each moment the **agent** runs a loop: it calls a tool, reads the result, decides the next call, at most 6 steps, then writes a short explanation: what happened, why it mattered, what to try next time. Every claim cites `[F..]` (finding), `[t:..]` (time), `[K..]` (knowledge passage) or `[m..]` (moment).
- **The tools (13)** live on our own **MCP server** `cs2-demo`: `list_rounds`, `get_round_stats`, `get_match_totals`, `list_findings`, `get_finding`, `get_round_timeline`, `get_player_state`, `get_player_history`, `select_moments`, `search_knowledge`, `request_clip`, `list_matches`, `find_moments`. Every tool named in the proposal exists. Each job gets an allow-list: explanations get read tools, a per-round Ask gets only that round's tools, a cross-match question gets 4 tools.
- **The match and player IDs are fixed by code**, not chosen by the model, so the model cannot look at someone else's match.
- **Where:** [`coach/agent.py`](../../apps/api/app/coach/agent.py), [`coach/tools.py`](../../apps/api/app/coach/tools.py), [`coach/mcp_server.py`](../../apps/api/app/coach/mcp_server.py), [`coach/jobs.py`](../../apps/api/app/coach/jobs.py).

### Step 9 — The verifier checks every answer

- **What it checks:** every cited ID exists; every number matches the cited evidence or round stats to the precision it is written with (Polish decimal commas included); a sentence with a number or a callout must cite something; the language is right (stopwords plus a guard against Cyrillic); no tool syntax and no claims about aim technique.
- **On failure:** one repair with the list of errors fed back to the model; if that fails, a template sentence, which the UI labels as such.
- **What it does not check:** meaning. Six sentences that pass today are written down as tests marked "known limit" ([`tests/coach/test_verify_audit.py`](../../apps/api/tests/coach/test_verify_audit.py)): a flipped meaning ("a teammate traded your death" for an untraded death), a wrong zone, seconds reported as metres, damage reported as health, a number written as a word, and an invented cause.
- **Where:** [`coach/verify.py`](../../apps/api/app/coach/verify.py).

### Step 10 — The Studio and Ask

- **Studio:** clip, 2D radar and explanation side by side, driven by **one shared playback clock**. Clicking a citation seeks the radar to that moment. A rating line (an HLTV 2.0-style approximation computed in code, not by the model) sits above the moment list.
- **Ask:** every round has its own chat whose tools can only see that round. A question like "Does this happen in other rounds too?" makes the agent call `get_player_history` through MCP; the numbers in the answer come from that tool. Answers stream to the screen.
- **Since 23 Nov, Ask answers like a coach:** it answers the question first, says whether it was a real mistake, a fair call that didn't work out, or just a lost duel, and gives one concrete thing to do next time. It looks up the round timeline (including each side's buy) before answering. Prompt `answer_question.v7`.
- **Extras not in the proposal:** accounts and roles, Steam sign-in, an admin panel, share links that open a read-only Studio with radar (Steam IDs replaced by aliases like `p1`), a Progress page across matches, and a practice plan.

---

## 3 The proposal against the application, section by section

**Done** = in the code, tested, used by default. **Changed** = done differently from the proposal, on purpose. **Partial** = some of it exists. **Missing** = no code or no results.

### 3.1 What the prototype does (proposal section 2)

| Proposal | Status | How to explain it |
|---|---|---|
| Upload `.dem` or `.dem.zst` | Done | Streamed, magic bytes checked, capped decompression |
| Parse with demoparser2 into rounds, positions, kills, grenades, economy | Done | 100 of 102 training demos parsed in the 22 Nov check; fresh FACEIT demos parse since the 23 Nov parser upgrade |
| Pick one of ten players; radar while the rest runs | Done, improved | Roster first, then player + focus + language, then the full parse |
| Detectors produce findings; per-round stats | Done | 10 detectors, 6 on; findings have IDs and evidence; round stats per player |
| The model picks five or six moments, mixing mistakes and good plays | Changed | Exactly 3 + 3, at most 2 of one type; the ranker is the fallback and the baseline |
| CS Demo Manager records a clip of each moment from the player's view | Done (Windows) | Recorded in advance; every frame decoded to check it |
| The agent explains each moment, with map knowledge and citations | Done | Tool loop, MCP, citations, verifier; map notes only for Anubis and Mirage |
| Studio: clip, radar and explanation side by side; Ask tab | Done | One shared clock; Ask per round and across matches |
| English, Polish or Dutch | Changed | English and Polish. Dutch dropped on 25 Oct; the UI no longer offers it |
| Rounds the agent did not pick can be opened on demand | Done | Every round opens on the radar and has its own Ask |

### 3.2 The AI techniques (proposal section 3)

| Technique | Status | Where | How it works, in words |
|---|---|---|---|
| **3.1 Self-hosted LLM**, llama.cpp, no hosted model anywhere | Done; **default model changed** | [`coach/llm_client.py`](../../apps/api/app/coach/llm_client.py), [`core/config.py`](../../apps/api/app/core/config.py) | llama-server exposes an OpenAI-compatible API on our PC. The client sends tool definitions and JSON schemas, sets sampling per model family, sends a fixed seed, and separates the model's "thinking" from its answer. Since 23 Nov the default is **Gemma 4 26B-A4B** (4-bit, IQ4_XS); Qwen3-14B is still supported. See 3.9 for why. No hosted API is called anywhere: not in the app, not for data, not as a judge. |
| **3.2 Agent with tool calling**, bounded, traced | Done | [`coach/agent.py`](../../apps/api/app/coach/agent.py), [`services/traces.py`](../../apps/api/app/services/traces.py) | Loop of at most 6 steps, then the model must answer. Each run is one JSON line in a trace file: prompt, tool calls, output, verifier result, model, prompt version, policy version, sampling settings and git commit. The same agent does explanations, Ask and cross-match questions. |
| **3.3 MCP**, own server `cs2-demo` | Done | [`coach/mcp_server.py`](../../apps/api/app/coach/mcp_server.py), [`apps/mcp/`](../../apps/mcp/) | The 13 tools, a match-overview resource and 3 prompts are registered on an MCP server. The agent is an MCP client **by default** (the 23 Nov traces show `toolsBackend: mcp`). It works over stdio or HTTP with a token, so any other MCP client could use the same tools. A test shows MCP and direct calls give identical results. |
| **3.4 RAG**, hybrid BM25 + bge-m3 + rank fusion | Partial | [`data/knowledge/`](../../data/knowledge/), [`rag/`](../../apps/api/app/rag/) | Our own map notes are split into 158 passages (Mirage 66, Anubis 50, general 42, **Ancient 0**) and indexed in SQLite FTS5 with BM25. The dense half (bge-m3 vectors) and reciprocal rank fusion are written but switched off, because no embedding server runs. The model cites passages as `[K..]`; the verifier only accepts passages retrieved in the same run. Passage IDs were made stable on 23 Nov so old citations keep working. The player's own history is searchable through `get_player_history` and `cross_match_findings` ("11 of your 21 rounds"). |
| **3.5 QLoRA fine-tuning** | Missing | [`services/dataset.py`](../../apps/api/app/services/dataset.py), [`ml/finetune/build_dataset.py`](../../ml/finetune/build_dataset.py) | Verifier-passed conversations can be exported as chat training data. The export now uses the corpus split, so no match can be in both train and test. There is no training script, adapter or result yet. |
| **Verifier** (not AI, but essential) | Done; blind to meaning | [`coach/verify.py`](../../apps/api/app/coach/verify.py) | Section 2, step 9. Its known limits are now written as tests. |
| **Video output** | Done | [`processing/video_clips.py`](../../apps/api/app/processing/video_clips.py) | Player-view clips; since today they cover the whole play and 3 s after the round end |
| *Not in the proposal:* human notes as teaching examples | Done, new | [`coach/examples.py`](../../apps/api/app/coach/examples.py), [`annotation/examples.py`](../../apps/api/app/annotation/examples.py) | Up to two of Aleksander's notes on the same kind of finding go into the prompt as quoted opinions. Only training-split matches, never the same match. Since today the corpus manifest decides the split, so a test match can never leak in. Present it as few-shot learning, the step before fine-tuning. |

### 3.3 Data (proposal section 4)

| Proposal | Status | Detail |
|---|---|---|
| About 100 matches, own and friends' plus a few pro demos | Done, different mix | 148 demo files in 146 match groups: 110 professional and 38 FACEIT; 75 Anubis and 73 Ancient. The proposal's own fallback ("add professional demos from HLTV") was used |
| Split by match, about 70 / 15 / 15 | Done | 100 / 26 / 20 match groups (about 68 / 18 / 14 %), sealed test set, a fixed seed |
| About 150 labelled rounds, 30 double-labelled for Cohen's kappa | Started | 137 clip reviews by Aleksander on 3 professional matches (2 Ancient, 1 Anubis). One labeller only, so no kappa yet. The kappa and precision/recall code exists |
| Top 6 picks by both of us on 20 matches | Missing | Scoring code for overlap@6 exists |
| 150 test questions (50 per language) | Missing | 3 fixed questions per language in the model comparison script |
| About 130 knowledge sections | Done for 2 maps | 158 passages, none for Ancient |
| Only derived data in the repository | Done | Raw demos stay outside; label notes are kept out of git (`.gitignore`); shared links replace Steam IDs with aliases |
| Ask friends before using their matches | Open | The manifest's `trainingPermitted` column still says `false` for every match; update it to match your decision |

### 3.4 Technical plan (proposal section 5)

| Part | Proposal | Today |
|---|---|---|
| Backend | Python, FastAPI | Same |
| Frontend | Next.js (React) | Same, Next.js 15 with the Porcelain design (section 4.1) |
| LLM serving | llama.cpp | Same |
| Base model | Qwen3-14B Q4_K_M, Gemma as alternative | **Gemma 4 26B-A4B IQ4_XS by default since 23 Nov**; Qwen3-14B kept |
| Tools | Own MCP server `cs2-demo` | Same |
| Retrieval | SQLite FTS5 + bge-m3, rank fusion | FTS5 on; bge-m3 and fusion written, off |
| Fine-tuning | QLoRA with PEFT, export to GGUF | Not started |
| Clips | CS Demo Manager | Same, through HLAE, on Windows |
| Hardware | RTX 5080; RTX Pro 6000 later | RTX 5080 only |
| Tests and CI with a mock model | | **Done**: 494 API tests and 116 labeller tests, no GPU needed; GitHub Actions ran green on 23 Nov |
| Docker Compose; one evaluation command | | Compose exists; one evaluation command does not |

### 3.5 Evaluation plan (proposal section 6)

| What | Proposal metric | Status |
|---|---|---|
| Detectors | Precision and recall per detector; kappa | **Precision started** (section 5.2). No recall, no kappa |
| Moment selection | Overlap@6 and NDCG against both students' picks | Code exists; no picks yet |
| Grounding | Share of valid citations, matching numbers, fallback rate | Pass rates from traces exist; the hand grounding audit is not done |
| Agent | 150 questions: tool choice, task success, steps, time | Not started |
| Retrieval | Hit@k and MRR, BM25 vs hybrid | Not started |
| Explanation quality | Blind 1–5 ratings, shuffled | The blind A/B tool exists in the admin Lab; no ratings yet |
| Users | 5–10 players | Not started |
| Model table | No-LLM baseline, base 14B, fine-tuned 14B, bigger model | Partial: Qwen3-14B vs Gemma 4 12B on one match (22 Nov). No baseline row, no 26B row, no fine-tuned row |

### 3.6 Division of work (proposal section 7)

The proposal split the work: Paweł the data and tools side (demos, parsing, zones, detectors, MCP, clips, Studio, evaluation runner); Aleksander the model side (knowledge base and RAG, serving, agent, prompts, verifier, fine-tuning, question set, ratings, model comparison).

What really happened, and what an examiner can see in git: 110 commits on the current branch, 75 authored by the Claude coding agent and 35 by Paweł; none by Aleksander. Paweł built the whole pipeline and the model side too, with AI coding agents (Claude Code, Codex, Cursor), reviewing and testing their output. Aleksander's work is the **labels**: 137 clip reviews with written notes, which directly changed three detectors and the Ask prompt.

**Say it plainly.** Then say the split for December (section 7): Aleksander owns the grounding audit, blind ratings, the question set and the fine-tuning pilot. And show you can both explain the main path.

### 3.7 Risks (proposal section 8): which ones happened

| Risk in the proposal | What happened |
|---|---|
| A 4-bit 14B model too weak for reliable tool use | Partly. Qwen's Polish was poor and it repaired more often. We moved the default to Gemma 4 26B-A4B; constrained JSON, one repair and the template fallback all exist |
| Fine-tuning does not fit in 16 GB | Not reached yet |
| Clip recording is slow | Yes. Clips are recorded only for chosen moments, in advance, and the radar always works without them. CS2 and the model cannot run at full size together, so the model is started with 4 GB kept free |
| Labelling takes longer than planned | Yes. One labeller, 3 matches so far. Ask for the reduced numbers (section 7) |
| Map notes contain mistakes | Ancient has no notes at all yet |
| Not enough demos from friends | Yes, professional demos fill the corpus, as planned |
| *Not foreseen:* CS2 updates break tools | Happened twice in a week: the parser (fixed by upgrading demoparser2) and the HLAE recorder (fixed by updating HLAE). Both are documented |

### 3.8 Scorecard for one slide

- **Product flow:** 10 of 10 steps work (2 done differently on purpose).
- **AI techniques:** 3 done and used by default (LLM, agent, MCP); 1 partial (RAG); 1 missing (QLoRA). Verifier and video done.
- **Evaluation:** 1 of 7 measurements started (detector precision); the tools for 4 more exist; no results yet for those.

### 3.9 Scope changes, with dates and reasons

| Change | When | Why |
|---|---|---|
| Mirage → **Ancient** (with Anubis) | 25 Oct | Owner's scope decision; Ancient and Anubis are in the current competitive pool |
| Dutch dropped; English and Polish only | 25 Oct | Neither of us can judge Dutch answers; less to evaluate |
| 5–6 moments → **3 mistakes + 3 good plays** | 22 Nov | A balanced review; at most 2 of one type so one detector cannot fill it |
| Ask became **per round**, tools bound to that round | 22 Nov | Answers stay on the question; fewer wrong citations |
| Default model Qwen3-14B → **Gemma 4 26B-A4B** | 23 Nov | Gemma wrote clearly better Polish and fewer repairs in the 22 Nov comparison (that was the 12B). The 26B-A4B is a mixture-of-experts model: about 4B parameters are used per token, so it stays fast, and with 4 GB kept free for CS2 it uses 12.5 of 16.3 GB. **Not yet backed by the formal comparison**: say so |
| Detector meanings changed | 20–24 Nov | From the labels: untraded death, shot while moving and opening duel became context, not mistakes; several rules narrowed (section 5.2) |

---

## 4 What changed since the defence guide (23 Nov afternoon to tonight)

### 4.1 Monday 23 November, afternoon and evening

**Coach quality, from Aleksander's Ancient notes:**
- **Ask answers like a coach** (prompt v7): before, it hedged ("the available findings cannot establish…") and never called a tool. Now it looks up the round timeline, the player's numbers and everyone's positions first, judges "real mistake / fair call / lost duel", and gives one concrete next step. Buy type per side was added, because the model had called a Glock round a "pistol round".
- **Unused utility** stopped flagging: deaths with less than 10 s on the bomb or after a defuse; the last player alive against 3 or more (owner's rule: that is not the player's fault); deaths within 3 s of the player's own kill.
- **Opening duel** stopped flagging a lost opening duel when a teammate traded the killer within 5 s. On the training labels precision went from 6 of 14 to 6 of 11.
- **Aleksander's claims were checked against Valve's weapon data**, not just accepted: pistols and SMGs lose 2–3× accuracy when running (fine to flag less), but the Deagle and Five-SeveN lose 5–12× (still worth flagging), rifles 20–29×. This is a good example of "we don't blindly trust the labeller either".
- Policy became **v1.2**.

**Application:**
- **Parser upgrade** for the newest CS2 update (section 2, step 3).
- **Default model switched** to Gemma 4 26B-A4B; the launcher now starts the model, recording and the production web build with one command, and keeps the Studio reachable from the MacBook over the private Tailscale network.
- **Full UI/UX audit on every page** (Porcelain design): the clip keeps its 16:9 shape (no black bars), the radar no longer covers the kill feed, layered shadows on floating panels, a calmer type hierarchy, one icon style, the "Next moment" button no longer hidden, player names in the health slots, raw tokens like `entry_kill` and `[K...]` no longer leak into the text, a Stop button for Ask, and phone layouts fixed.
- **Retry** for failed processing; **shared reviews** now show the radar replay read-only, with Steam IDs replaced by aliases; **match scores** fixed (they were counted from the wrong team and included the knife round); **knowledge passage IDs** made stable.
- **Ancient callout zones**: 20 zones, 99.5 % of positions covered.
- **Everything committed and pushed** to the `dev` branch (commit `8e9bac2`, 312 files); both GitHub Actions workflows (API and web; Labeller) passed. Aleksander's notes files are kept out of git.

### 4.2 Tuesday 24 November (today)

1. **Aleksander's Anubis notes arrived:** 47 clip reviews on one professional Anubis match. His full export now has **137 reviews on 3 matches**.
2. **A data-leak guard.** His labeller had exported old split values (a test match marked train, two training matches marked "unassigned"). Now the **corpus manifest always decides the split** of a match it lists, for both the coach examples and the exported notes. Two new tests prove it: a match the labeller calls train but the manifest calls test is kept out, and the reverse is let in.
3. **We found why many notes disagree with today's findings:** Aleksander's labeller is an **old build**. He judged the v1.0 detectors on the old round parser (knife round kept, half-time marker as a fake round, which caused his "same clip twice" complaints). So his round numbers and finding IDs do not match today's analysis, but the **absolute ticks** in each label do. Joining by tick is the safe way.
4. **Detector policy v1.3**, from the Anubis notes:
   - **Unused utility** now skips a death when one of the player's own grenades went off within 10 s before it, or when the player had used utility earlier and died holding only one grenade. On the Anubis match it goes from 15 flags to 6, and 4 of those 6 are ones Aleksander called mistakes. On the Ancient training match it goes from 11 to 1. The cost: it also drops 5 flags he called mistakes, but in all five his note blames something else (peeking before the smoke, positioning).
   - **Trades count at any distance** as a good play. He praised 6 trades made from 6 to 30 m away ("runs to mid and trades his teammate"); the old 5 m limit hid them. All 18 trades on both matches are now reported. The 5 m limit stays only for deciding whether a *missed* trade was the player's to make.
5. **Clips that contain the whole play:**
   - Findings can now carry a **span** (start and end): a trade from the teammate's death to the trade kill, a multi-kill from the first to the last kill, a clutch from its start to the last clutch kill. Before, a clutch was timed at its start and a multi-kill at its last kill, so kills fell outside the clip. 9 of his clips ended less than 1 s after their last finding.
   - The ranker, the model's picks and the labeller all widen the clip window to the span.
   - Recordings may run 3 s past the round end.
   - This changed the `Finding` data contract in Python, TypeScript and the contracts document together, as the project rules require.
6. **A written plan** for using the notes properly: [NOTES-TO-COACH-PLAN-2026-11-24.md](../coach/NOTES-TO-COACH-PLAN-2026-11-24.md). Steps: 0 upgrade his labeller and stamp the detector version on every label; 1 join notes to today's analysis by tick and measure *judgement* precision and *selection* quality; 2 clip windows (**done today**); 3 one shared round-context helper (buy type, players alive, score, phase) used by the detectors, the ranker and the selection prompt; 4 new detectors his notes ask for, only once labelled.
7. **Checks tonight:** 494 API tests pass, 3 skipped, 6 "expected failures" (the six verifier limits written as tests); 116 labeller tests pass; the web typecheck is clean. **Today's changes (29 files) are not committed yet.**

### 4.3 Items from the 23 Nov "still open" list: what is closed now

| Open on 23 Nov | Tonight |
|---|---|
| Failing labeller test | Closed: 116 of 116 pass |
| No seed sent to the model | Closed: a fixed seed is sent; traces store the seed, sampling, policy version and git commit |
| Dutch still offered in the UI | Closed: only English and Polish |
| Fine-tuning split by hash, could leak | Closed for matches in the manifest: the corpus split is used |
| No CI for the API | Closed: the "API and web" workflow ran green on 23 Nov |
| Ancient has no zones | Closed: 20 zones |
| Label files could be published by accident | Closed: notes files are git-ignored |
| Verifier false passes | **Still open**, now documented as 6 known-limit tests |
| Ancient has no map notes | **Still open** |
| Dense retrieval off | **Still open** |
| QLoRA | **Still open** |
| The evaluation tables | **Still open** |

---

## 5 The numbers, and exactly what each one measures

Put a denominator and a date on every number you show. Never call a checker pass rate "accuracy".

### 5.1 Engineering and runtime

| Number | What it measures | What it does not measure |
|---|---|---|
| 494 API tests + 116 labeller tests pass, no GPU, under 3 minutes | The code does what it specifies, on synthetic data, with a mock model | Coaching quality |
| 6 "expected failure" tests | The verifier's known blind spots, kept visible on purpose | |
| 146 match groups, 100 / 26 / 20 by match, sealed test | A leak-free data split | |
| 100 of 102 training demos parse (22 Nov) | Parser robustness | |
| Gemma 4 26B-A4B: 12.5 of 16.3 GB VRAM with 4 GB kept free; a coach-sized request in about 4.3 s | It runs on one gaming PC next to CS2 | |
| Qwen3-14B: 13.2 GB at 32k context; full review of a 22-round match in 71 s (22 Nov) | Same, for the proposal's model | |

### 5.2 The labels: how good are the detectors?

**What Aleksander did.** He watched each detected moment as a player-view clip in our labeller and marked it **correct**, **wrong** or **unsure**, with a written note, and (on Anubis) a separate play rating: good, neutral or mistake.

**Two different questions hide in "correct".** The button was meant to mean "did the event really happen?" (signal). On Ancient he also used "wrong" for "not important"; on Anubis he used the play rating for that. Keep the two apart when you talk:

1. **Signal precision** — did the detector's event happen?
2. **Judgement** — was it really a mistake (or a good play), and was it worth showing?

**Signal precision, single-finding clips only** (a clip with several findings has one verdict, so it cannot be attributed to one detector), latest verdict per finding, unsure left out, scored with `python -m eval.label_tool score` against the corpus manifest:

| Detector | Train + validation | Test (report only, never tune) |
|---|---|---|
| Good plays | 7 of 10 | 3 of 3 |
| Opening duel | 5 of 9 | 1 of 1 |
| Shot while moving | 5 of 13 | — |
| Untraded death | 3 of 7 | 1 of 4 |
| Unused utility | 3 of 9 | 1 of 1 |
| **All** | **23 of 48 (48 %, 95 % CI 34–62 %)** | 6 of 9 |

Per-detector counts are too small for intervals; say them as counts. The 23 Nov guide reported 14 of 39 (36 %) on the Ancient labels only; the Anubis labels raised it.

**Judgement, from the Anubis notes:** 42 of 47 events were real. But for "shot while moving" he rated the play good 13 times, neutral 4 times and a mistake only 3 times; for "untraded death" 5 good, 4 neutral, 3 mistake. None of his 5 "wrong" verdicts on Anubis says the event did not happen: three are about the clip (it missed the kill, or the moment was unimportant) and two say "not a mistake".

**What all 137 notes say** (rough keyword counts, for orientation):
- about 40: "the event is real but it is not a mistake" (lost a duel, unlucky, traded);
- about 22: "not a significant moment" (a routine kill);
- about 19: "pistol or eco round, a risky play is fine";
- 9 clips ended before the decisive action;
- about 13 praise or ask for "changed position after the kill", "waited for the flash", "peeked with a trade partner".

**The story for the slide** (this is your strongest evidence, say it like this):

> "Our detectors usually find real events. Where a human disagreed, it was mostly about judgement: was it a mistake, and did it matter in this round? That is exactly the part the proposal said rules do badly and a model should add. We used the notes three ways: we narrowed several detectors, and the uncertain ones (untraded death, shot while moving, opening duel) now count as context, not mistakes; we fixed clips that cut before the kill; and we wrote a plan to give the detectors, the ranker and the model the round context (buy type, players alive, score) they need to judge importance. We will re-measure on rounds nobody has looked at."

**Caveats to say before they are asked:**
1. One labeller, so no agreement (kappa) yet.
2. Precision only: the labels cover what the detectors flagged, so they say nothing about what they missed (recall).
3. The labels judged the **v1.0** detectors on an old build. The rule changes were checked by re-counting on the same **training** matches. That shows a rule does what we intended; it is not a new precision figure. The honest re-measure is on fresh rounds.
4. 9 verdicts are on a test-split match. They were never used for tuning, and the coach examples can no longer see them (today's guard).
5. Professional matches are not our target users' games.

### 5.3 The model

| Number | What it measures | What it does not |
|---|---|---|
| September pilot, 2 matches: Qwen3-14B 66 of 72, Gemma 4 12B 71 of 72 explanations passed the checker | Checker pass rate | Correctness |
| 22 Nov, one Anubis match, EN + PL, 2 repeats: Qwen 19/20 explanations and 12/12 Ask, 4 repairs, selection 42 s; Gemma 4 12B 20/20 and 12/12, 1 repair, 54 s | Pass rate and speed | Quality; but reading the texts: Gemma's Polish was clearly better, Qwen hedged more |
| 23 Nov, real use with Gemma 4 26B-A4B (traces): 27 moment explanations, 23 passed first time, 4 after one repair, 0 templates; 4 of 5 moment selections accepted, 1 fell back to the ranker; 4 of 4 Ask answers passed; 1 of 5 review summaries fell back to a template | How the current default behaves in practice | A controlled comparison: different matches, no repeats |
| Time recorded in the traces (23 Nov): explanation median 1.3 s, Ask 2.3 s, cross-match Ask 4.5 s | Model time per job | Time on screen, which is longer |

---

## 6 Honest limits: say them before they are asked

1. **Passing the checker does not mean the advice is right.** Show one known-limit sentence: "A teammate traded your death [F12]" passes for an untraded death. Then say: "That is why the evaluation includes a hand grounding audit, and why we wrote these cases down as tests."
2. **The research question is not answered yet.** No template-versus-model comparison, no moment-pick comparison, no ratings, no user study.
3. **Fine-tuning has not started.**
4. **Retrieval is keyword only**; "hybrid" cannot be claimed.
5. **Ancient has zones but no map notes**; Anubis is the fully supported map.
6. **The default model changed without the formal comparison** (3.9).
7. **Labels: one person, three professional matches, an old labeller build.**
8. **Today's changes are not yet in the stored reviews.** A review keeps the rules it was made with (v1.2 for every review stored now); v1.3 and spans apply when a match is re-run.
9. **Studio's own player still stops at the round end**; the extra 3 s after the round only shows in the clips themselves and in the labeller.
10. **No hosted version.** The Studio runs on the home PC and is reached over a private network.

---

## 7 What is left until 6 December, and what to ask the teachers

### 7.1 The work, in the order that raises the grade most

| # | Do | Proposal promise it answers | Size |
|---|---|---|---|
| 1 | **Blind template-versus-model test**: same moments, shuffled, both of you rate correctness, usefulness, specificity and a feasible next action 1–5, EN and PL | Research question; model table baseline row; explanation quality | 1–1.5 days |
| 2 | **Grounding audit** of about 100 verifier-passed answers, plus cheap meaning checks (for example, refuse "traded" in a sentence citing an untraded-death finding) | Grounding | 1.5 days |
| 3 | **Labels round 2**: update Aleksander's labeller first (notes plan step 0); Paweł labels 20 of his rounds for kappa; about 30 fresh validation rounds with "did it happen?" and "worth showing?"; missed events on 10 rounds for recall | Detector precision, recall, kappa | 1.5 days |
| 4 | **Join notes by tick and measure judgement precision and selection quality** (notes plan step 1), then the round-context helper (step 3) | Moment selection; the "what matters" claim | 1.5–2 days |
| 5 | **Moment picks** on 10 test matches, both of you, before seeing the system's picks; report overlap@6 | Moment selection | half a day |
| 6 | **Retrieval**: run a bge-m3 server, 40 queries, BM25 vs hybrid by Hit@k and MRR | RAG | half a day |
| 7 | **Ancient notes** (about 30), or declare Ancient replay-only for coaching | Maps | 1 day, or 1 hour |
| 8 | **QLoRA pilot** on about 200 verified, reviewed training examples; measure citation-format errors and wrong-language slips, base vs adapter. Otherwise a written descope with the dataset statistics | Fine-tuning | 1–2 days |
| 9 | **User study** with 5 players | Users | 1 day |
| 10 | **One evaluation command** and a clean-clone run by the other student | Reproducibility | 1.5 days |

### 7.2 What to ask the teachers

1. **Approve the smaller evaluation:**

   | Measure | Proposal | Ask to report instead |
   |---|---|---|
   | Labelled rounds | 150, 30 double-labelled | about 60, 20 double-labelled, on the 6 enabled detectors |
   | Moment picks | 20 test matches | 10 test matches, both students |
   | Test questions | 150 (3 languages) | 40 (20 EN, 20 PL) |
   | Fine-tuning | QLoRA plus comparison | one pilot if time allows, otherwise a documented descope |
   | User study | 5–10 players | 5 players |
   | Maps | Mirage + Anubis | Anubis fully evaluated; Ancient as you decide |

2. Is "rule-written versus model answer on the same evidence, judged blind on whether the suggested action is feasible" a fair test of what the model adds?
3. Which matters more to you in December: **finding the right moment**, or **helping the player choose a better action**?
4. Is the model change (Qwen3-14B → Gemma 4 26B-A4B) acceptable if the final table compares both?
5. Ancient: full coaching (notes), or replay and labels only?
6. Is any hosted deployment expected? If not, we drop it formally.
7. How should we disclose the use of AI coding agents in the report?

---

## 8 The presentation (10 minutes: 5 to present, 5 for questions)

The format was confirmed on 24 November, late: ten minutes per group, five to explain where you stand and five for questions on your reasoning and the theory. The run sheet's section 5 now has the 5-minute script and the 8-slide deck; the text below is the longer version, kept for reference.

The minute-by-minute script is in the [run sheet, section 5](WEDNESDAY-RUN-SHEET-2026-11-25.md#5-the-10-minutes-5-to-present-5-for-questions). In short: problem, architecture, the paused setup screen, then **your own FACEIT Anubis review from 23 Nov** (no consent question): a good play with its clip and citation, a mistake visible on video, Ask with an MCP tool call, a trace line, then one stored moment that **today's rules drop**, which shows the labels → rule change → re-measure loop live. Then limits, plan vs reality, and the asks.

**Slides to make** (one idea each): title; problem; architecture; how one review works (section 2 as a strip); plan vs reality scorecard; the labels and what we changed; limits; plan to 6 December with the reduced evaluation; asks.

---

## 9 Questions to expect, with answers

**"Why do you need a language model at all?"**
Our labels answer it: the detectors find real events, but a human disagreed mostly on whether they were mistakes and whether they mattered. Choosing 6 of 20–40 findings, weighing the round's context, linking to map knowledge and answering free questions in two languages is judgement and language work. And we test it: the ranker with templates is the baseline row; if the model doesn't beat it, we report that.

**"How do you stop it making things up?"**
Three layers. Architecture: the model only sees tool results with IDs, and code fixes which match and player it can see. The verifier: every citation must exist and every number must match its evidence, otherwise one repair, then a labelled template. Measurement: a hand grounding audit. Then show a false pass yourself.

**"Why did you change the model from the proposal?"**
The proposal said the final choice comes from the evaluation, and Gemma was always the named alternative. On 22 Nov Gemma 4 12B wrote clearly better Polish and needed fewer repairs than Qwen3-14B. The 26B-A4B version uses only about 4B parameters per token, so it is fast, and it fits next to CS2 when we keep 4 GB free. The final table will compare both; we have not yet done that controlled comparison.

**"What does '23 of 48' mean?"**
Of 48 single-detector clips from the training and validation matches, a human confirmed the event in 23. It is signal precision of the old v1.0 rules, by one labeller. It is not recall, not agreement, and not the precision of today's rules.

**"You changed rules after seeing the labels. Isn't that overfitting?"**
We only tuned on training-split matches, the test match's labels are excluded by code, and we do not report a "new" precision on the same labels. The next labelling round is on rounds nobody has seen.

**"Is MCP just decoration?"**
It is the default path in every trace. The 13 tools are standard, logged and reusable by any MCP client, and the clip recorder can sit behind the same interface. A test shows MCP and direct calls return identical results. The cost is milliseconds against seconds of model time.

**"Is your retrieval hybrid?"**
Keyword search is on. The dense half and rank fusion are implemented but off until we run an embedding server; then we compare BM25 with hybrid by Hit@k and MRR.

**"Did you fine-tune?"**
Not yet. The exporter turns verifier-passed traces into training data split by match. Fine-tuning comes last because it needs reviewed data and a fixed evaluation to show it helped. Plan: one QLoRA pilot measuring citation-format and wrong-language errors, or a documented descope.

**"How do you judge moment selection when importance is subjective?"**
Each of us picks a top 6 independently before seeing the system's picks. We report overlap@6 for the ranker and the model, and our agreement with each other as the ceiling. The notes plan adds a "worth showing?" question to every label.

**"Any data leakage?"**
Split by match, 20 sealed test matches, a fixed seed. Since today the corpus manifest always decides a match's split, so a wrong label export cannot leak a test match into the prompts. The fine-tuning export uses the same split.

**"What about privacy?"**
Raw demos never go into the repository, label notes are git-ignored, and shared links replace Steam IDs with aliases. Professional demos are public; friends are asked first.

**"What happens when the model or CS2 is down?"**
The radar and findings always work; explanations fall back to labelled templates; clips fill in later.

**"Who did what? Did an AI write the code?"**
Truthfully: Paweł built the pipeline and the coach with AI coding agents and reviewed and tested their output; the git history shows it. Aleksander labelled 137 clips and his notes drove the detector changes. In December Aleksander owns the grounding audit, ratings, question set and fine-tuning pilot.

---

## 10 Before Wednesday: checklist

**Tonight or tomorrow morning**

1. **Start with Gemma and without recording.** All five stored reviews were written by **Gemma 4 26B-A4B**, but the showcase script starts **Qwen3-14B** unless you add `-Gemma`. `-NoRecording` skips Docker, the recorder database and Steam; the review's clips are already recorded and still play.
   ```powershell
   powershell -ExecutionPolicy Bypass -File .local\teacher-demo-2026-11-25\start-showcase.ps1 -Gemma -NoRecording
   ```
2. **The review is chosen.** The private record (`.local/teacher-demo-2026-11-25/evidence.md`) now names it, with its six moments, the order to show them and the Ask questions. It is your own FACEIT Anubis match, made with rules v1.2, all six clips ready.
3. **Do not re-run the review you will show.** A re-run would apply v1.3, but it re-picks the moments, writes new texts you haven't read, and needs CS2 to record new clips. Show the stored review and say "this review was made with yesterday's rules; today's changes apply on the next run".
4. **Leave one upload paused** at "Set up your review" for the roster-first point. None exists at the moment. Upload before you leave home, never live in class.
5. **Back up** `.local/data` before the presentation.
6. **Record the 3-minute fallback video** and take screenshots of one Ask answer and its trace line.
7. **Optional:** commit today's 29 changed files to `dev`, so CI runs on them and the teachers could see them. Nothing from today is committed yet.

**Do not claim:** that passing the checker means the advice is right; that anything is fine-tuned; that retrieval is hybrid; that Ancient is fully supported for coaching; that a cloud version exists; a precision figure for the v1.3 rules.

---

## 11 How this brief was checked

**Checked on 24 November:** the proposal text; the 22–23 Nov audit, run sheet, improvement plan and defence guide; the session records of 23–24 Nov; the uncommitted diff; `analysis/policy.py`, the detectors, the tool list, `config.py`, the language list, the dataset split, the verifier tests; the five stored reviews and the 23 Nov traces; the corpus manifest (counts only); the label exports, scored with the project's own tool; GitHub Actions history. Ran the API tests (493 passed, 3 skipped, 6 expected failures), the labeller tests (116 passed) and the web typecheck (clean).

**Not checked:** a live model run, a CS2 recording, the Studio in a browser, the production web build, or the hosted labeller. The 26B mixture-of-experts description comes from the model's published name and its measured speed, not from a benchmark of our own.
