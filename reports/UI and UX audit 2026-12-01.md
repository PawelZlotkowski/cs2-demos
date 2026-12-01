# UI and UX audit, 1 December 2026

How this was done: three read-only code audits (Studio match view; Coach page, navigation and entry flows; accessibility, design rules and robustness) plus a walkthrough of the running app at 1440, 1024 and 375 px wide. File and line references come from the auditors' reading of the code and were not each re-checked. Items marked **live** were seen in the running app. Nothing here was tested with a screen reader, in Firefox or Safari, or with real users. /admin, /label and /lab were left out.

## 1. Where the app stands against what was built this week

| Area | 30 November | Now |
|---|---|---|
| Ancient knowledge | 0 cards | 72 cards (callouts, T side, CT side, utility, rotations) |
| Anubis knowledge | 48 unreviewed drafts, written before the January 2026 rework | 85 cards, each checked against the rework |
| General knowledge | 42 cards | 113 cards, with economy and game numbers read from the game files |
| Search | English keywords only; "how to entry on Ancient" returned "Communication" | Keywords plus bge-m3 embeddings on the CPU, Polish aliases, map and side inference |
| Polish questions | No useful result | Top result correct for 0.86 of the Polish test questions (hybrid) |
| How the coach gets knowledge | Only if the model chose to call a tool | The app searches first on every question |
| Uncited map advice | Passed the verifier | Rejected; "no notes" when nothing fits |
| How-to questions | No path; every prompt was about the player's match | Answered in the Studio Ask tab and on the Coach page, up to eight numbered lines with card citations |
| Measurement | None | 70 English and Polish questions, one command |
| API tests | 522 passed, 1 failed | All passing (see the chat summary for the last count) |

Against the 15-step plan in the research report: steps 1 to 8 are done (step 2 without the in-game check, step 8 without the second embedding model comparison). Step 10 is partly done (fundamentals and roles are written, without level tags). Not done: step 9 (provenance and licence files, hiding unreviewed cards), 11 (video notes), 12 (statistics from your own demos), 13 (150 questions and human labels), 14 (patch-diff script) and 15 (lineup table, reranker).

## 2. What the running app showed (live)

1. **Studio Ask answers how-to questions.** "How do I hold B site?" in an Anubis match returned eight numbered lines, each on its own line, with knowledge-card citations.
2. **Coach page answers were thrown away while a match was being analysed.** The message was "The analysis changed while answering. Reload the review and ask again." Fixed in `apps/api/app/api/routes.py` with a test; it takes effect after a Studio restart.
3. **At 1024 px wide the whole coach panel is hidden.** Explanation, Ask and evidence collapse behind one small "Coach" button in the playback bar. A laptop or a half-width window therefore shows a replay with no coaching on screen.
4. **On a phone the peek shows the verifier note, not the explanation.**
5. **A lost match (10 to 13) showed "3 good, 0 to fix".** All three moments were titled "Multi-kill". One explanation described three kills over 49.3 seconds as a multi-kill and ended with "The available findings cannot establish the quality of your shooting technique." This is one match, so it is an observation, not a rate, but it is the largest limit on how useful an explanation can be.
6. **The Coach page still says it only knows your matches.** The lede, the placeholder ("Ask about your habits across matches") and all three suggested questions are about matches; nothing says how-to questions work.
7. **A knowledge card opens at the end of the whole answer**, far from the line that cited it, and the chip shows only an id such as K42767, repeated on several lines.
8. **A how-to answer is footed "Model answer, checked against the findings."** It was checked against knowledge cards.
9. **Three suggestion pills and the input take about a quarter of the Ask panel's height** while a long answer scrolls in the rest.
10. Text contrast on the panel measured fine: explanation text 11.2:1, inactive tab 5.6:1, citation chip 14.2:1.

## 3. Bugs, most severe first

### Break the coach

| # | What the user experiences | Where | Smallest fix |
|---|---|---|---|
| B1 | An Ask answer still being written is thrown away when the round changes (next moment, a citation into another round). How-to answers also vanish from the thread on a round change, because the thread is filtered by round. | `studio/[matchId]/page.tsx:1974` (`key={activeRound.id}`), `CoachPanel.tsx:80-83`, `:166` | Key the panel by match, let pending turns finish, tag each turn "Round N" instead of filtering |
| B2 | Clicking a citation inside an Ask answer moves the playback, but the panel stays on Ask, where the Analysis content is hidden. The user never sees the explanation they clicked towards. | `page.tsx:939-957`, `studio.css:2090` | Switch to Analysis in `onFinding` and `onMoment`; offer "Back to the answer" |
| B3 | After pressing Stop, the next question fails with "The coach is still answering your last question." | `coach/page.tsx:133-136`, `:268-299`; `routes.py:519-520` | Disable sending while a turn is pending; cancel the GPU job when the client disconnects |
| B4 | The Coach page thread is lost on every refresh or player switch. | `coach/page.tsx:52`; `api.askHistoryAcross` exists and is never called | Load history on player change, as the Studio panel does |
| B5 | With the model off, "How do I entry on Ancient?" returns two of the player's own findings. | `jobs.py` fallback in `ask_across` | Say the coach model is off, or list the top retrieved card titles |
| B6 | Fixed today: answers discarded while another match is analysed. | `routes.py` `_ask_stream` | Done; restart needed |

### Break the link between text and replay

| # | What the user experiences | Where | Smallest fix |
|---|---|---|---|
| B7 | Clicking a coach mark on the timeline shows finding B in the header while the explanation, band, path and lens still belong to moment A. | `page.tsx:1439` | Route marks through `seekFinding` |
| B8 | Following a finding that is not in a moment wipes the explanation being read and drops to "Explain round N". | `page.tsx:687-688`, `:1698` | Keep the current moment when the finding is in the same round |
| B9 | Jumping to a moment in another round briefly shows a clickable "Explain round N" link that starts a model job, and the header keeps the old round's finding. | `page.tsx:428`, `:670-673` | Derive the active moment from the id and round number; clear the selected event |
| B10 | The lens and path follow whichever player is "followed", so they can jump to a teammate while the "You" ring stays on you. | `RadarView.tsx:76/91`, `page.tsx:990-999` | Use the coached player while a moment is active |
| B11 | Radar and timeline can freeze while a whole-round clip plays after a round change (from code, not reproduced). | `usePlaybackClock.ts:202-278` | Keep the bound video element in state and in the effect's dependencies |
| B12 | `[t:..]` citations always seek inside the loaded round, which is wrong for notes and overview text about another round. | `page.tsx:945-948` | Carry the round with the citation, or do not render the chip outside a moment |
| B13 | Choosing a round from "All rounds" that holds a picked moment shows "Explain round N" instead of the prepared explanation. | `page.tsx:639` | Open the round's moment when it has one |
| B14 | In Radar mode the moment clip never appears; the only hint is "Clip ready" on the rail. | `page.tsx:1272` | Dock the clip, or show a "Watch clip" action |

### Other flow bugs

| # | What the user experiences | Where | Smallest fix |
|---|---|---|---|
| B15 | Raw errors reach the user ("Failed to fetch", "Internal Server Error", "[object Object]" for a 422) at 26 call sites. | `lib/api/client.ts:94-104` | Map by status in `errorOf` |
| B16 | "Not found" is detected by message text, so a 500 mentioning "not found" tells the user their match was deleted. | `components/NotFound.tsx:15` | Check the 404 status |
| B17 | Nothing times out; a hung model leaves explanation, plan and roster spinning forever. | `client.ts:106`, `:437` | Default `AbortSignal.timeout` |
| B18 | Leaving the upload page mid-transfer cancels the upload silently. | `upload/page.tsx:19` | `beforeunload` guard and a Cancel button |
| B19 | On a shared review link, knowledge citations show "Passage not found" to signed-out viewers. | `r/[token]/page.tsx:469`, `:481` | Pass `passages={false}` |
| B20 | Any user sees "Add a note (admin)" when the Lab is on, then gets "You do not have access". | `coach/page.tsx:58-62` | Use the admin role |
| B21 | Sign-in drops the query and hash, so a citation link opened with an expired session lands on the first moment. | `AuthProvider.tsx:79` | Keep search and hash in `next` |
| B22 | A new Coach page answer can land out of view; no scroll follows it. | `coach/page.tsx:235-265` | Scroll the newest turn into view |
| B23 | The processing page polls every 0.8 s forever, also in hidden tabs and on 401. | `processing/[id]/page.tsx:104-123` | Back off, stop on 401, pause when hidden |
| B24 | The hidden round clip is re-seeked about 20 times a second while the radar plays. | `usePlaybackClock.ts:192` | Sync only when the clip is visible or is the clock master |
| B25 | Opening Ask shows the oldest question, not the latest. | `CoachPanel.tsx:114-117` | Scroll after the thread becomes visible |
| B26 | The Ask context line is hidden from everyone, screen readers included. | `studio.css:3112` | Remove the rule and show one line of context |
| B27 | A long unbroken question makes the Ask thread scroll sideways. | `studio.css:2123` | `overflow-wrap: anywhere` |
| B28 | The home page makes a chain of requests on every window focus. | `app/page.tsx:12-23`, `:54` | Re-run only while a match is processing |
| B29 | Low: the kind line is never coloured; overlapping timeline marks ignore severity; Ask always reports the radar view; the picked-because line can show a raw `[F..]`. | `studio.css:1585`, `page.tsx:423`, `CoachPanel.tsx:137`, `findings.ts:78` | Small one-line fixes |

## 4. Making the coach Ask clearly visible

Today Ask is reachable from four places: the fourth link in the top capsule ("Coach", same weight as Home, Matches and Progress), a small pill at the bottom of Home that only shows once a match is reviewed, the second of four tabs in the Studio, and a small input under the Studio panel. Nothing on Matches, Processing, Progress or Settings links to it, and a new user with no match cannot ask anything.

In order of value for effort:

1. **Say what can be asked.** Rewrite the Coach page lede, placeholder and label ("Ask about your matches or how to play Ancient and Anubis") and split the suggestions into "Your matches" and "How to play", in the chosen language. One file (`coach/page.tsx`) plus small styles.
2. **An "Ask the coach" action in the top bar**, next to "Add match", on every page (`layout.tsx`, `pages.css`).
3. **Keep the coach on screen at laptop widths.** At 1180 px and below, keep a narrow coach column or a visible strip with the explanation's first line and the Ask field, instead of one "Coach" button (`studio.css`).
4. **Let anyone ask how-to questions**, including a player with no analysed match. Skip the 404 for how-to questions and render the Ask field in the empty state (`routes.py`, `deps.py`, `coach/page.tsx`).
5. **Ask in the Analysis tab.** After an explanation loads, show one suggested question as a pill above the Ask field ("Ask about this moment") and a count on the Ask tab; restore the context line (`CoachPanel.tsx`, `studio.css`).
6. **Link Studio and Coach page both ways.** "Ask across all your matches" under the Studio Ask field; "Open in the Studio" under a Coach page answer that cites one match.
7. **Use the processing wait.** While a demo is being analysed, offer "Ask the coach how to play Anubis" with the question prefilled (needs item 4).
8. **Mention Ask on Welcome** and in the "review ready" state.

## 5. Pointing the player to the moment

1. **"Play this moment"**: seek to the start, play, stop at the end, press again to replay (`page.tsx`, `studio.css`). Today selecting a moment only pauses at its start.
2. **Frame the camera on the fight.** Aim at the coached player and the opponents for the moment's window, not the whole round's area (`lib/replay/camera.ts`, `page.tsx`).
3. **Readable finding chips.** `[F3]` should read like "Untraded death 1:12"; hovering already lights the timeline mark (`CoachText.tsx`, `page.tsx`).
4. **Say which match and round on the Coach page.** "match 2, F3" becomes "Anubis, round 7" and navigates without a full reload (`routes.py` `extra()`, `CoachText.tsx`, contracts).
5. **Timeline marks and citations always go through one path** that selects the moment, seeks with a lead-in and switches to Analysis (fixes B2, B7, B8, B9).
6. **Keep the coach lane on phones** (marks only) instead of hiding it (`studio.css:3205`).

## 6. Better explanations

1. **Three labelled parts instead of one prose block**: "What happened", "Why it matters", "Next time", with "Next time" in its own tinted tile. Needs a new prompt version (`explain_moment.v7.md`) and small changes in `CoachExplanation.tsx` and `studio.css`.
2. **Show the picked-because line in the panel**, through the citation renderer, and label the evidence tiles "Evidence".
3. **Open a knowledge card under the line that cites it**, label the chip with the card's title, and collapse repeated citations of the same card (`CoachText.tsx`).
4. **Correct the footer for how-to answers**: "checked against the knowledge cards".
5. **Do not end an explanation with a verifier disclaimer.** "The available findings cannot establish the quality of your shooting technique" reads as noise; move it to the source tile or drop it when the question did not ask about technique.
6. **Connect a moment to a card.** Under an explanation, offer "How to play this" with the best-matching knowledge card for the zone and side (the search already takes map, side and zone words).
7. **What the review picks matters more than how it is laid out.** A loss with "0 to fix" and three "Multi-kill" moments gives the player nothing to change. Check the moment selection on a few lost matches before polishing layout.

## 7. Accessibility

Contrast pairs that fail (computed from the tokens, glass blended over bone):

| Pair | Where | Ratio | Needed |
|---|---|---|---|
| Green "clip" label on glass | `.mom-clip` | 4.40 | 4.5 |
| Dead player name on the HUD | `.hud-slot[data-dead]` | 2.68 | 4.5 |
| Dead CT health bar | same | 2.47 | 3 |
| Input border | every `.input` | 1.22 | 3 |
| Ask field against its sheet | `.ask-field` | 1.05 | 3 |
| Pink bead on bone or panel | `.add-bead`, `.choose-demo span` | 2.39 / 2.93 | 3 |
| Strong pink as text under 24 px | `--accent-strong` | 3.66 | 4.5 |

Findings:

- **High:** Polish answers are read with the English voice. No answer container sets `lang` (five components); only the shared page does.
- **High:** whole regions are `aria-live`, so every tool step, every restored answer and every error (twice) is announced. Use one small status node.
- **Medium:** form errors are not tied to fields (no `aria-describedby` or `aria-invalid` anywhere).
- **Medium:** small targets: round-history cells 11 px wide, timeline marks 22 by 24 px, the panel collapse button 22 px.
- **Low:** text under 12 px in 23 declarations; the versions page has no `h1`; the inset radar in clip view is a clickable `div`; the radar is one image with a fixed label.

Checked clean: only Mona Sans is loaded; skip link on every page; reduced motion and reduced transparency are handled; nothing autoplays; Studio shortcuts ignore inputs; the tab list has roles and arrow keys; menus close on Escape and return focus.

## 8. Design-system and code health

- **Reading content sits on glass.** Thirteen non-floating blocks (tables, forms, the coach thread) get the glass background and a float shadow (`tokens.css:168-173`), against "glass only floats".
- **`studio.css` still carries the pre-Porcelain stylesheet** with the Porcelain layer appended from line 2941: 86 selectors defined more than once, 19 `!important`, about 40 classes no longer used, including the whole old lane timeline (roughly lines 1066 to 1460).
- **Values bypass the tokens:** 11 hex colours, 35 literal radii, about 211 px spacings, 15 px font sizes, 18 literal durations, 5 ad-hoc shadows.
- **Dividers:** 37 `1px solid` borders in `studio.css`, which the spec forbids (some are dead or overridden).
- **Four different language pickers with two labels** ("Polski" and "Polish").
- **Eleven different breakpoints** across the app; 1024 and 768 fall between rules.
- **`admin.css` is loaded on every screen** and collides with Studio rules.
- **The clock re-renders the 2,000-line Studio page every animation frame** with no memoised children (cost not profiled).
- **One app-wide error boundary:** a throw in the radar replaces the whole Studio.
- The avoid-ai-design scanner found nothing in 150 files; it only checks what code can prove.

## 9. Suggested order for the days left

1. **First:** restart the Studio (B6), then B1, B2, B3, B4 and Ask-visibility items 1 to 3. These decide whether the coach can be found and trusted in a demo.
2. **Second:** B7 to B10, "Play this moment", readable chips, the knowledge card under its line, and the three-part explanation.
3. **Third:** `lang` on answers, the live-region fix, the error mapping (B15), then the in-game check of the Ancient and Anubis cards.
4. **Leave:** the CSS clean-up, token debt and breakpoints. They are real, but nobody watching a demo will see them.
