# 19 Decisions

Related: [01 Product scope](./01-PRODUCT-SCOPE.md), [04 Anti-AI rules](./04-ANTI-AI-DESIGN-RULES.md), [22 Changelog](./22-CHANGELOG-DESIGN.md)

Don't reverse any of these without the owner's approval. Each lists the decision, the reason and the consequence.

1. **Gameplay or radar is the primary surface.**
   - *Reason:* the replay is what the user came to understand.
   - *Consequence:* the side columns stay narrow, the panel can be hidden, the stage takes leftover width, and there are no dashboard modules.
2. **The LLM interprets structured analysis; it never replaces it.**
   - *Reason:* trust and evaluability.
   - *Consequence:* every claim cites a finding ID, numbers come from code, and there is a verifier in the pipeline.
3. **About 5 or 6 selected moments per match.**
   - *Reason:* learning value over exhaustiveness.
   - *Consequence:* a ranker with a stated "picked because" reason, and no full event log in the UI.
4. **Semantic colour: orange for a mistake, blue for a good play, ink for everything structural.**
   - *Reason:* colour must mean something.
   - *Consequence:* no category colours. Shapes (▲ ● ◇) carry meaning alongside colour.
5. **No generic chatbot.**
   - *Reason:* the Coach is a contextual query layer.
   - *Consequence:* it lives in the panel's Ask tab. No bubbles, avatars, greetings or standalone page.
6. **No generic dashboard cards.**
   - *Reason:* they fail the product-specificity test.
   - *Consequence:* use lists, tables, spacing and dividers, a maximum 6px radius, and no shadows on static content.
7. **The timeline is first-class.**
   - *Reason:* the product is time-based.
   - *Consequence:* a labelled Coach lane, an interval bracket, previous and next event, slider semantics, and linked states.
8. **Gameplay and Radar share one clock and one context.**
   - *Consequence:* switching views never changes the time, the moment, the overlays or the Coach context.
9. **Video time is authoritative.**
   - *Consequence:* overlays sit on a paused GSAP timeline set from media time. There are never free-running overlay animations.
10. **One primary overlay at a time.**
    - *Reason:* the footage must stay readable.
    - *Consequence:* secondary marks at 55% opacity and sequenced in time; secondary text labels are hidden on mobile.
11. **A shared label per moment.**
    - *Reason:* the stage, timeline and panel must read as one instrument.
    - *Consequence:* the same words and the same outlined "live" chip in all three places.
12. **Restrained motion.**
    - *Consequence:* GSAP only for time, space and continuity; CSS for small state changes; instant keyboard actions; reduced motion respected.
    - *Amended by the owner, 1 Dec 2026 (for the 9 Dec demo):* pages rise in once on mount, skeletons carry a sheen, and the coach's thinking line shimmers; loops only for real in-progress states. Inventory in [11](./11-MOTION-SYSTEM.md).
13. **Visible personalisation, evidence only.**
    - *Consequence:* every "N of M" claim is shown with dots and the list of matches. No gamification.
14. **Stage-first responsive behaviour.**
    - *Consequence:* secondary UI collapses first. Tablet uses a drawer and mobile uses a bottom sheet with the key finding visible when collapsed.
15. **Honest processing.**
    - *Consequence:* real stages, and only counts that exist. No fake percentages.
16. **Self-hosted models only.** (Owner, 26 Sep 2026)
    - *Reason:* the owner wants the whole system to run on hardware they control; no paid or third-party model APIs.
    - *Consequence:* Qwen3-14B Q4_K_M on llama.cpp (RTX 5080), a larger open model on an RTX Pro 6000 later. No hosted LLM for the app, training-data generation or evaluation judging. Human ratings are the primary quality signal.
17. **One coached player per match, chosen after parsing.** (Owner, 26 Sep 2026)
    - *Consequence:* a player picker between parsing and analysis; findings, moments and answers are per player (SteamID64).
18. **The LLM selects the moments from code statistics; clips are recorded afterwards.** (Owner, 26 Sep 2026)
    - *Reason:* recording is slow, so only chosen moments get clips.
    - *Consequence:* refines decision 3: the ranker is an LLM agent over findings and round stats with a verifier and a code-ranker fallback; picks mix good plays and mistakes. CS Demo Manager records one clip per moment from the chosen player's view. Any other round can be analysed on demand. The all-rounds Studio layout is temporary.
19. **Coach in three languages.** (Owner, 26 Sep 2026)
    - *Consequence:* answers in English, Polish or Dutch per user setting; callouts stay English; UI copy stays English.
20. **Ask sits next to Analysis.** (Owner, 26 Sep 2026)
    - *Consequence:* the Studio panel has two tabs, Analysis and Ask; the Coach still follows decision 5.

21. **The Analysis Studio has a light and a dark theme; the older olive-dark style is dropped.** (Owner, 27 Sep 2026)
    - *Reason:* the owner wants both modes; the Analysis Studio tokens already define both.
    - *Consequence:* the chrome follows the system setting until the user picks System, Light or Dark in the top bar (stored per browser as `rr.theme`). The stage stays dark in both. The chartreuse accent, Big Shoulders and IBM Plex from the earlier direction are not used. See [03](./03-DESIGN-SYSTEM.md) and [26](./26-DESIGN-POLISH-PLAN.md).

22. **Sign in with Steam plus a local password.** (Owner, 27 Sep 2026)
    - *Reason:* Steam gives the SteamID every CS2 tool uses; the password keeps sign-in working offline.
    - *Consequence:* auth lives in the API with server-side sessions; see [27](./27-ACCOUNTS-PLAN.md).
23. **The app runs on the owner's private PC only for now.** (Owner, 27 Sep 2026)
    - *Consequence:* no LAN, tunnel or public exposure; study participants use that PC. Revisit HTTPS and hardening before exposing it.
24. **Matches arrive by manual upload only.** (Owner, 27 Sep 2026)
    - *Consequence:* no Steam share-code or FACEIT automatic import in the prototype.
25. **Labelling, evaluation and dataset review live in an in-app Lab.** (Owner, 27 Sep 2026)
    - *Consequence:* an admin-only Lab page (Runs, Labels, Evaluation, Dataset, Study) replaces the scripts as the main way to do T17, T51, T61 and T62; see [29](./29-FEATURE-ROADMAP.md).
26. **The Coach has its own page.** (Owner, 27 Sep 2026)
    - *Consequence:* a top-bar Coach page with Ask across matches, a practice Plan and Knowledge; the Home ask bar hands off to it. Decision 5 still applies. See [29](./29-FEATURE-ROADMAP.md).
27. **The Studio Round tab comes after the Coach page.** (Owner, 27 Sep 2026)
    - *Consequence:* R04 is built after R05 and R06.

28. **The Porcelain visual direction.** (Owner, 15 Nov 2026)
    - *Reason:* the owner wants a premium, distinctive front end for the 25 Nov showcase. Earlier dark, hairline and print-style directions read as generic.
    - *Consequence:* the spec is [`.cursor/skills/rr-porcelain-ui`](../../.cursor/skills/rr-porcelain-ui/SKILL.md) and the reference is `prototype/glass/g1-porcelain.html`.
      - Bone porcelain chrome. Frosted glass only on floating navigation, the moment stack, the playback dock and the status island; reading content stays on solid sheets.
      - The radar is a dark game screen: the real radar art, flat player dots in Counter-Strike side colours (T yellow, CT blue), and a white ring for the coached player.
      - Pink marks you and your selection in the chrome. Mistakes are red triangles and good plays green circles.
      - Mona Sans replaces Hanken Grotesk, Archivo and Newsreader.
      - Corners are concentric (28 px sheets, 16 px tiles, pill controls) with spacing and tinted tiles instead of dividers.
      - Critically damped springs for motion.
    - *What this replaces:*
      - Decision 4: blue no longer marks a good play, because blue is the CT side.
      - Decision 6: radii above 6 px are allowed, and floating layers cast shadows; there are still no card grids or dashboard tiles.
      - Decision 21: light theme only for now; a dark mode can follow later.
    - Decisions 1, 2, 3, 5, 7–15 and the rest stand.
