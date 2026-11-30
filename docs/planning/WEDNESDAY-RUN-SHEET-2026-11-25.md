# Wednesday 25 November — run sheet

How to make the teacher presentation work, and what to say. **Updated on 24 November, late night, for the real format: 10 minutes per group, 5 to present and 5 for questions** (an intermediary, practice defence worth 10 % of the course grade). The questions test your reasoning and may touch the theory: prepare with the [course map](GENAI-COURSE-MAP-2026-11-25.md), which explains every course topic as we use it. The full comparison with the proposal is in the [interim brief](INTERIM-BRIEF-2026-11-25.md); more questions are in its section 9. The private details (which review, which moments, links) are in `.local/teacher-demo-2026-11-25/evidence.md`.

Keep player names, Steam IDs, match IDs and tailnet host names out of this file: the repository is public.

## 1 What changed since the 22 November version

| 22 Nov plan | Now | Why |
|---|---|---|
| Qwen3-14B runs the live demo | **Gemma 4 26B-A4B** | Every stored review was written by Gemma on 23 Nov, so live Ask answers should come from the same model |
| The review made on 22 Nov | **One of your own FACEIT Anubis reviews from 23 Nov** | The 22 Nov review and its paused upload were deleted on 23 Nov. Your own match needs no consent to be projected |
| Recording on during the day | **Recording off** | All six clips of the review are already recorded, and ready clips play with recording off. Fewer things to start (no Docker, no Steam) |
| Detector rules v1.1 | The review was made with **v1.2**; the code is now **v1.3** | Today's rules apply only when a match is re-run. **Do not re-run the review you show**: it would pick new moments, write new texts and need new clips |
| A paused setup upload ready | **None exists** | Make one before you leave home (section 3) |

Checked on 24 Nov: 494 API tests and 116 labeller tests pass with no GPU, the web typecheck is clean, and running the v1.3 detectors read-only on the chosen match drops one of its stored moments: the player's own grenade went off 3.5 s before the death, and the labels judged such deaths good utility use.

## 2 Which setup to use

**Route A, as before: the home PC runs everything; the school laptop is only a browser on the tailnet.**

| Route | How it works | For | Against |
|---|---|---|---|
| **A (recommended)** | The PC runs the model, API and production Studio. The laptop opens the Studio over Tailscale | One machine, nothing to install on the laptop | Needs the PC on at home and a network that lets Tailscale through (phone hotspot as backup) |
| B | The Mac runs Studio and API with a copy of the data; only the model is reached over Tailscale ([Mac steps](TEACHER-PROTOTYPE-2026-11-25.md#run-the-demo-on-the-mac)) | Radar and stored reviews survive a network failure | Many install steps on the Mac; not rehearsed |
| **C (always)** | A 3-minute screen recording plus screenshots, played locally | Works with no network and no GPU | Not live |

**Start command on the PC** (private script; it starts the model, then the production Studio, then the tailnet share on 8443, and keeps the PC awake):

```powershell
powershell -ExecutionPolicy Bypass -File .local\teacher-demo-2026-11-25\start-showcase.ps1 -Gemma -NoRecording
```

- `-Gemma` loads Gemma 4 26B-A4B with 4 GB of VRAM kept free: about 12.5 of 16.3 GB used, a coach-sized request in about 4.3 s.
- `-NoRecording` skips Docker, the recorder database and the Steam check. Clips already recorded still play.
- Without `-Gemma` it starts Qwen3-14B, and new answers would come from a different model than the stored texts.
- Keep the script window open. It restarts the model or the Studio after three failed one-minute checks.
- Turn the share off afterwards with `tailscale serve --https=8443 off`. Never use `tailscale serve reset`: it also removes the existing 443 mapping.

## 3 Preparation

### Tuesday evening (24 November)

1. **Start route A** with the command above.
2. **Open the chosen review from the laptop over Tailscale.** Check the Matches page, the Studio, the Clip button, a citation click (the radar seeks), and the coach panel. Write the rating line into the private record.
3. **Warm up Ask** with one question in a round you will not show. Check the answer comes back and passes the checker.
4. **Optional: the paused setup upload.** The 5-minute talk has no time for the setup screen; make it only as a backup for a question about the roster-first flow. Upload a **train-split** Anubis professional demo through the Studio and stop at "Set up your review". Don't press Start, and don't use a test-split demo: the sealed test set must stay unseen. Write its link into the private record.
5. **Take screenshots for route C and for questions:**
   - one Ask answer and its trace line from `.local/data/traces/<date>.jsonl` (tool, arguments, result, verifier, model, prompt and policy version, seed, git commit);
   - the Ask thread from another stored match where you asked whether utility would have changed an eco round (private record, "Limits"). It shows the missing round context. Don't open that match live.
6. **Route C, recorded on 24 Nov:** a 66-second video of the live-demo steps in section 5 (m4 clip and citation, m3 clip, the Coach question answered live by Gemma). It is in the private folder next to the cheat sheet. Copy it onto the laptop.
7. **Back up** `.local/data`.
8. **Rehearse twice**, timed, from a cold start: restart the PC, run the start command, open every page once.

### Before you leave home on Wednesday

- Pause Windows Update for a week. Set Sleep to Never on mains power. Close CS2 and any game.
- Run the start command. It prints the laptop link. Open it on your phone over Tailscale before you leave.
- Optional: turn on Remote Desktop yourself, so the laptop can reach the PC over Tailscale if something needs a restart.

### Wednesday, 60 minutes before

- PC: script window open, `tailscale serve status` shows the 8443 share.
- Laptop: the slides in one tab (Present mode), the review on m4 in a second tab. The recording and screenshots open locally. Charger and hotspot ready.
- Open the review once and press play, so the first load is warm.

## 4 Fallback rules on the day

| If… | Then… |
|---|---|
| The laptop cannot reach the PC | Route C: play the recording and talk over it. Say it was recorded on 24 Nov from the same build |
| An Ask is not back within 30 s, or comes back as a template | "This is the template fallback the system uses when the model is not available." Then show the saved screenshot |
| The Studio shows an error | Switch to the recording at the same step. Do not debug live |
| A teacher asks for something not rehearsed | Answer from the slides; offer to show it after the session |

## 5 The 10 minutes: 5 to present, 5 for questions

**Slides:** the deck "Round Reviewer interim defence" (claude.ai artifact, private until you share it; it downloads as PowerPoint or PDF from its Share menu). Slides 1–7 are the talk, with key points only; slides 8–14 go deeper, for questions. The slides carry no speaker notes: what to say, the click-by-click demo and short answers to likely questions are in the private cheat sheet, `.local/teacher-demo-2026-11-25/CHEAT-SHEET.md`.

The moment labels (m1–m6) are those of the chosen review; the private record lists what each one is.

| Time | Who | Slide | What to say (short) |
|---|---|---|---|
| 0:00–0:10 | Paweł | 1 Cover | "Round Reviewer is an AI coach for CS2 demos. It runs on one gaming PC, and it is not allowed to make anything up." |
| 0:10–0:35 | Paweł | 2 The problem | "A demo records everything. Nobody knows where to look." Then the question: can a model on one gaming PC pick the moments that matter and explain them without inventing anything? |
| 0:35–1:30 | Paweł | 3 How it works | The title is the design rule: "Code decides what happened. The model decides what matters." Code lane: demo, detectors, findings. Model lane: MCP tools, Gemma agent, verifier, Studio. |
| 1:30–3:00 | Paweł | 4 Live demo | **m4**: Clip, then click `[F15]`, and the radar seeks. **m3**: a few seconds of the teammate-flash clip. Then **Coach** in the top bar: click the suggestion "Where do I die most often, and what should I do instead?" and point at the cited moments and `[K..]` passages. |
| 3:00–3:40 | Paweł | 5 What works today | Four numbers (6 moments, 13 MCP tools, 137 clip reviews that changed 3 detectors, 610 tests) and the course topics: five used, RAG half, fine-tuning next, diffusion not used on purpose. |
| 3:40–4:30 | Paweł | 6 What is still wrong | Four limits found in our own tests: the checker reads form, not meaning; the rules miss round context; the agent cannot say where you die; retrieval is keyword only. Plus the checker false alarm fixed last night. |
| 4:30–5:00 | Paweł | 7 Until 6 December | Five next steps, then "Questions?" |
| 5:00–10:00 | Both | In detail 8–14 | Open the slide that fits the question: 8 one question end to end, 9 tool calling and MCP, 10 grammar and verifier, 11 retrieval, 12 the model on the GPU, 13 fine-tuning, 14 the human labels |

**Cut from the 15-minute plan:** the paused setup screen (mention the roster-first choice on slide 3 if there is time), the trace screenshot (show it only if asked how you debug or evaluate), m2 live (mention it on slide 6 if asked about the rule changes), m1 (only if asked about round context), and the asks to the teachers (one sentence at most: "We'd like your view on a smaller evaluation; it's in our brief").

**If the demo fails:** go straight to the recording at the same step and keep to time. Never debug live: the 5 minutes cannot stretch.

**Checked live on 24 Nov, late** (production Studio, Gemma 4 26B-A4B, recording off):

| Step | Result |
|---|---|
| m4 Clip | Plays: a 12-second, 1280-pixel player-view clip |
| m4 `[F15]` citation | Moves the radar to 3 s before the trade |
| Round Ask, "What should I have done differently with my utility here?" | Passed the checker first time, 1.3 s, no tool calls (the round's findings are already in the prompt) |
| Round Ask, "Does this happen in other rounds too?" | First try: **template fallback**. A round's tools only see that round, so the model said it could not tell, and the checker rejected that sentence twice ("round 5" counted as a number without a citation). **Fixed the same night** in `coach/verify.py`, with a test: naming the round being asked about no longer needs a citation. Asked again: model answer, passed first time, 3.7 s. It still only says "I can only see this round", so ask cross-round questions on the Coach page |
| Coach page, "What mistake do I repeat most across my matches?" | Passed first time, 5.2 s, 6 MCP tool calls (`list_matches`, `get_player_history` ×5) |
| Coach page, "Where do I die most often, and what should I do instead?" | Passed first time, 4.0 s, 4 MCP tool calls: `list_matches`; `find_moments` with an unknown detector, which returned an error listing the real ones; a retry with `untraded_death`; then `search_knowledge`. Cited moments and two `[K..]` passages. **This is the live question** |

The warm-up questions were asked in round 5 and on the Coach page, so round 13 (m3) has no Ask history.

## 6 Numbers to have ready

Use the [brief](INTERIM-BRIEF-2026-11-25.md) for anything more: section 3.8 for the plan-vs-reality scorecard, 3.9 for scope changes, 5 for every number with what it measures, 6 for the limits, 7 for the plan.

The numbers most likely to be asked about:

- **Tests:** 494 API and 116 labeller tests pass with no GPU; 6 "expected failures" are the checker's known limits, kept as tests on purpose.
- **Data:** 146 match groups split by match, 100 / 26 / 20, sealed test set.
- **Labels:** 137 clip reviews by Aleksander on 3 professional matches. Signal precision on single-detector clips from training and validation matches: 23 of 48. These judged the old v1.0 rules; never present a figure for today's rules.
- **Model:** 23 Nov traces with Gemma 4 26B-A4B: 27 explanations, 23 passed first time, 4 after one repair, 0 templates. Call these checker pass rates, not accuracy.
- **Speed:** a coach-sized request in about 4.3 s with 4 GB of VRAM kept free for CS2.

## 7 Do not

- Re-run the review you show, upload a demo live, record with CS2 live, or open `/admin` or the Lab.
- Say the advice is "verified correct", that anything is fine-tuned, that retrieval is hybrid, that Ancient is fully supported for coaching, or that a cloud version exists.
- Quote a precision figure for the v1.3 rules.
- Change code on Wednesday.

## 8 History: what the 22 November checks established

Kept because the numbers are still quoted.

| Fixed on 22 Nov | Checked how |
|---|---|
| Studio uploads were cut at 10 MB, so every real demo failed | A 118 MB demo: 502 before, 200 after |
| Playback jumped ahead after switching browser tabs | Typecheck |
| API tests read the personal `apps/api/.env` | Full suite passed without overrides |
| Coach text read "against 1 enemies" | New test |

Measured with **Qwen3-14B** on 22 Nov (llama.cpp, 32k context, one run each): 13.2 of 16.3 GB VRAM; a full review of a parsed 22-round Anubis match in 71 s (moment selection 54 s); Ask answers on screen in 10–13 s; the cross-round Ask made one MCP call to `get_player_history`.

The 22 Nov model comparison on one Anubis match (EN and PL, 2 repeats): Qwen3-14B passed 19/20 explanations and 12/12 Ask with 4 repairs, selection 42 s; Gemma 4 12B passed 20/20 and 12/12 with 1 repair, selection 54 s. Gemma's Polish was clearly better. This is why the default moved to Gemma, now the 26B-A4B version.
