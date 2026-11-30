# Using Aleksander's notes to improve findings, moments and selection

24 November 2026. Plan only; nothing below is implemented yet. Builds on [the 20 Nov detection research](DETECTION-QUALITY-RESEARCH-2026-11-20.md) and [clip audit](DETECTION-QUALITY-CLIP-AUDIT-2026-11-20.md), and on detector policy `local-v1.2` (23 Nov).

Input: Aleksander's export of 24 Nov (`data/labels/Aleksander-notes-2026-11-24.json`), 137 clip reviews on three demos:

| Demo | Split (manifest) | Players | Reviews |
|---|---|---|---|
| metizport-vs-baks-m3 (Ancient) | train | MaiL09, Norwi, Plopski, forsyy | 74 |
| vitality-vs-fut-m3 (Anubis) | train | ZywOo, jL | 47 |
| borracheiros-vs-red-canids-academy-m2 (Ancient) | **test** | zock9 | 16 — evaluation only, never tuning |

## What the notes show

**1. Aleksander's labeller is an old build.** Every review was made against `local-v1.0` detectors and the old round parser:

- Round numbers are off by one (the knife round is kept), and the half-time marker became a phantom round. On metizport, tick 96630 is filed under both round 13 and round 14, which produced the three "same clip twice" complaints. One "running from the bomb explosion" death (tick 101615) falls after the real round end at 101598.
- `untraded_death` judged his **own** death, and pistol run-and-shoot was a "mistake". Both changed on 20 Nov.

The current parser was checked on the same demo (anc-072): 21 rounds, knife round dropped, half-time marker skipped, tick 96630 belongs to round 12 only. The existing tests in `apps/api/tests/analysis/test_round_data_fixes.py` already cover this. **So his round numbers and finding IDs cannot be joined to today's analysis, but the absolute ticks in each label can** (`footage.startTick/endTick`, `finding.tick`).

**2. The detected event is usually real; the judgement is what differs.** The labeller defines "correct" as "the factual signal happened". On Anubis, 42 of 47 verdicts are correct, yet mistake detectors were judged good play or neutral far more often than a mistake (shot while moving: 13 good, 4 neutral, 3 mistake). No "wrong" verdict on Anubis says the event did not happen. Three are about the clip and two say "not a mistake".

**3. Rough counts across all 137 notes** (keyword pass, overlapping, for orientation only):

| Pattern | Notes | Example |
|---|---|---|
| Event real but not a mistake (lost duel, unlucky, traded) | ~40 | "not a mistake, just lost a duel" |
| Not significant / routine moment | ~22 | "not a significant moment, player got a regular kill" |
| Pistol or eco context changes the judgement | ~19 | "eco round allows you to try risky plays" |
| Clip cut before the decisive action | 9 clips end < 1 s after their last finding; 3 clutches and 3 multi-kills span longer than the lead | "the video clip does not show when he kills two opponents and wins the round" |
| Praised or missing: position change after a kill, waiting for a flash, peeking with a trade partner | ~13 on position alone | "after each kill changed position" |

## The plan, in order

### 0. Upgrade Aleksander's labeller before he labels more (no code)

Everything else is wasted if new labels keep coming from the old parser and v1.0 detectors. The current build also has structured fields that none of his 137 labels carry (his build probably predates them): *Was this moment worth selecting?* (`selectionVerdict`) and the footage problem field (`footageStatus`). Those turn the two most common free-text complaints (routine moment, clip missed the action) into data.

While at it, add the analysis policy version (for example `local-v1.2`) to each snapshot in the notes export (`apps/api/app/annotation/clip_export.py`), so every label says which detector version it judged.

### 1. Join notes to today's analysis by tick (foundation for measuring)

Add an `episodes` step to `eval/label_tool.py` that turns note exports into **episodes**: demo SHA-256, player, absolute tick span, assessment (good / mistake / neutral), signal verdict, worth-selecting (when present), note text, and split from the manifest. Round and round clock come from the current parse via ticks, not from the label. Ticks outside every round are flagged as post-round.

Then score the **current** pipeline against them for each processed train/validation match:

- **Judgement precision per detector:** of today's findings whose tick lies inside an episode, how many did the human call a mistake (for mistake kinds) or good (for good kinds). This is the number that matters to a player, separate from signal precision.
- **Selection quality:** share of the coach's 6 moments that land on episodes judged routine, and share that land on episodes judged good or mistake.

Old `untraded_death` and `shot_while_moving` labels must not be scored against the new detectors of the same name, because the meaning changed. Join them as episodes (by time and judgement), never by detector name.

The same rule applies to coach examples: `apps/api/app/annotation/examples.py` matches notes by detector name, so a v1.0 note about the player's own untraded death can be shown as an example for the v1.2 detector about a teammate's death. Once exports carry the policy version, only use notes whose detector version matches. Until then, leave out `untraded_death` and `shot_while_moving` notes from snapshots older than v1.1.

### 2. Mark moments correctly: windows that contain the action

**Status, 24 Nov: implemented** (`Finding.span`, `play_window` in the ranker and verifier, a 3 s post-round tail in `time_utils.post_round_tail`, labeller grouping `overlapping-plays-v3`; migration note in `16-DATA-CONTRACTS.md`). Limits: the final round gets no tail because the demo's last tick isn't stored, and Studio's synced player still stops at the round end because its clock is capped there, so only the labeller and downloaded clips show the tail.

Two defects, both still in the current code:

- **Clips stop at the round-end tick.** When a kill or death ends the round, the round-end tick *is* that kill, so the clip stops on it with no aftermath. Studio clamps in `moment_window` (`apps/api/app/processing/moment_clips.py`) and the labeller clamps in `prepare` (`apps/api/app/annotation/media.py`). Allow a short post-round tail (about 3 s, never past the next round's freeze end) for the **recording** only. The radar stays clamped to the round.
- **Plays that span time are anchored at one instant.** A clutch is timed at the start of the clutch, so its kills fall after the 3–5 s tail. A multi-kill is timed at its last kill, so earlier kills fall before the 5 s lead when `spanS` > 5. Add an optional `span` (start, end round clock) to findings: clutch from start to last clutch kill, multi-kill from first to last kill, trade from teammate death to the trade kill. Then make the ranker (`_Candidate.window`, `rank_moments`) and the labeller grouping use the span. This changes the `Finding` contract: Pydantic, TypeScript and `16-DATA-CONTRACTS.md` together, per the detector skill.

Check: re-run the labeller batches for the three demos. No clip should end within 1 s of its last finding unless that is the round's final tick plus the tail, and every clutch or multi-kill clip should contain all of its kills.

### 3. Find the moments that matter in this round: round context

The context already exists in `MatchData` and in coach tools (`get_round_timeline` computes each side's buy, `players at t` computes who is alive), but neither the detectors nor the code ranker nor the selection prompt use it. Most "not a mistake" and "not significant" notes are decided by exactly this context.

**3a. One shared helper.** Add `apps/api/app/analysis/context.py` with `round_context(match, round_no, t, player_id)` returning:

- each side's buy (pistol, eco, force, full), moved out of `get_round_timeline` so the tool reuses it;
- score before the round;
- players alive on each side at `t`;
- phase: before plant, after plant, or round already decided.

**3b. Context-aware judgement in detectors.** These are not deletions. The finding stays, but its kind becomes `context`, so it can join a moment but never lead it as a mistake:

| Situation (from the notes) | Rule |
|---|---|
| Player's team on pistol or eco | Aggressive deaths and moving pistol fire are context, not mistakes |
| Player outnumbered by 2+ or last alive | Deaths are context; extends the owner's last-alive rule to `untraded_death` |
| Round already decided (bomb timer out, save) | No mistake findings; `unused_utility` already does this, so apply it everywhere |
| Opponents on eco | Good-play severity lowered: "regular gameplay" against an eco |
| Player's team on full buy, opponents on eco, player loses an AWP or rifle | Raise mistake severity: "losing an AWP on the opponents' eco round" |

Each threshold is a module constant with a comment naming its source ("Aleksander's notes, 24 Nov; tune on train only"), per the detector skill.

**3c. Ranker significance.** Today `rank_moments` scores by severity alone. Multiply by an impact factor from the context:

- kills or deaths that change the balance of the round: opening duel at 5v5, a trade, the round-deciding kill, around the plant or defuse;
- clutches and multi-kills;
- low impact for a lone kill or death with no change in the outcome.

Target: fewer than 1 in 6 picks on episodes humans call routine, measured with step 1.

**3d. Selection prompt v4.** Add one context line per candidate to `select_moments` (new `select_moments.v4.md`), for example: "R7, your side eco vs full buy, 3v4 at t, score 5–6, round lost". Add this rule: "Skip routine plays: a single kill or death that does not change the round's balance, unless it decided the round."

### 4. Later: new detectors the notes ask for (only once labelled)

These come up repeatedly and are not covered today. Add them only after step 0 produces structured labels for them, behind the `legacy-all` profile first:

- re-peeking the same angle after a kill instead of changing position (praised when done, criticised when not);
- peeking before your own or an enemy flash pops;
- solo peek with no teammate in range to trade, which overlaps the trade-spacing work in the 20 Nov research.

## How progress is measured

- Tune only on train and validation demos (`RR_CORPUS_MANIFEST`). The 16 borracheiros reviews are test-split and are reported only at the end.
- Report signal precision, judgement precision and selection quality per detector, from step 1, before and after each step. Report coverage too, so a lower count of findings is never mistaken for better precision.
- Event correctness and coaching correctness stay separate numbers, as the 20 Nov research requires.

## Suggested order and size

| Step | Size | Depends on |
|---|---|---|
| 0 Upgrade labeller, policy version in export | small | — |
| 2 Recording tail + finding span | small–medium (contract change) | — |
| 1 Episodes join and scoring | medium | — |
| 3a–3c Round context, gates, ranker | medium | 1 to measure |
| 3d Prompt v4 | small | 3a |
| 1 (examples filter) | small | 0 |
| 4 New detectors | large | 0 + new labels |
