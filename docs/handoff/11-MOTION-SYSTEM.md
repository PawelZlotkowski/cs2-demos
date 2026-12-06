# 11 Motion system

Related: [12 Skills](./12-SKILLS-AND-REFERENCES.md), [13 Accessibility](./13-ACCESSIBILITY.md), [06 Overlays](./06-VIDEO-OVERLAY-SYSTEM.md)

Motion must explain space, time, continuity, a relationship or a change of state. Otherwise, remove it. The rules come from Emil Kowalski's skills and the GSAP skills ([12](./12-SKILLS-AND-REFERENCES.md)).

## Inventory

This is every animation in the prototype.

| Animation | Tech | Duration and ease | Purpose |
|---|---|---|---|
| Overlay sequencing | GSAP paused timeline, driven by clip time | 0.24s in and out in clip time | Time: overlays appear at the right moment |
| Radar camera (`viewBox`) | GSAP tween | 320ms `power2.inOut` | Space: where the new moment is |
| Gameplay and Radar swap | GSAP Flip on both surfaces | 240ms `power2.inOut` | Continuity: the PiP becomes the stage |
| Rail selection indicator | GSAP Flip | 180ms `power2.inOut` | Relationship: which moment is selected |
| Moment switch, panel text | GSAP | 80ms out, 140ms in, opacity only | State change without a jump |
| Coach open and close | GSAP Flip (nested) | 220ms | Continuity of the panel body |
| Mobile sheet snap | GSAP (interruptible, `overwrite`) | 320ms `power3.out` | Follows the gesture |
| Segmented control pill | CSS transition | 200ms `cubic-bezier(.23,1,.32,1)` | State |
| Tablet drawer | CSS transform | 260ms `cubic-bezier(.32,.72,0,1)` | Where the panel came from |
| Button press | CSS `:active` | 140ms, `scale(.97)` | Feedback |
| Tooltip | CSS | 120ms. Instant when another is already open | Feedback without delay |
| Disclosure chevron | CSS | 180ms rotate | State |
| Processing bar | CSS keyframes, linear | 1.1s loop | Real in-progress status only |
| Coach answer text | JS interval | 2 words every 28ms | Imitates real SSE streaming |

## Rules

- **GSAP is for:** time-driven overlays, radar camera and paths, view continuity (Flip), gesture-driven sheets, and coordinated state changes.
- **GSAP is not for:** hover, button presses, simple opacity or colour changes, or decorative entrances. Use CSS for those.
- Use durations of 150 to 300ms for UI. Longer is allowed only for real gameplay movement or spatial camera moves.
- Use ease-out for entering and ease-in-out for movement. Never use ease-in for UI. Never animate from `scale(0)`.
- Animate only transforms and opacity. The `viewBox` tween is an SVG attribute, an accepted exception.
- **Keyboard actions are instant:** `[`, `]`, `V`, `/`, `,`, `.` and Esc. They repeat too often to animate.
- **Removed on purpose:** stage blur on moment switch, camera sway in the placeholder clip, upload drop fade. Page entrances came back on 1 Dec 2026 at the owner's request (below).

## Reduced motion

- **CSS:** under `prefers-reduced-motion: reduce`, transitions are limited to opacity and colour properties, and keyframe animation is disabled.
- **JS:** `REDUCE` skips Flip, the camera tween, the sheet tween, the text crossfade and word streaming.
- Overlay visibility still follows playback time. That is content, not decoration.

## React port

The GSAP React skill applies to the planned React app. Use `useGSAP` with a `scope`, and `contextSafe` for handlers. Keep the sequencing timeline paused and driven by media time, and revert it on unmount.

## In the React app (27 Sep 2026)

Built with CSS and the Web Animations API (`apps/web/src/lib/motion.ts`), without GSAP so far. It was audited against Emil Kowalski's `improve-animations` rules.

| Animation | How | Duration and ease |
|---|---|---|
| Gameplay and Radar swap | FLIP on the POV clip and the radar surface (click only; `V` is instant) | 240ms `--ease-in-out` |
| Rail selection indicator | FLIP on `.rail-ind` (click only) | 180ms `--ease-in-out` |
| Panel content on a moment switch | Opacity only (click only) | 140ms `--ease-out` |
| Overview and wrap-up | One-shot rise, 40ms stagger (60ms for drills); none when reached with `N` | 240ms `--ease-out` |
| Phone sheet | Follows the finger, with resistance past either end; a flick over 0.11 px/ms decides, otherwise the halfway point | 260ms `--ease-drawer` snap |
| Press feedback | `scale(.97)` on rail rows, round strip, icon buttons, transport, view switch; `scale(.99)` on picker rows | 140ms `--ease-out` |
| Processing stages | Colour eases; the tick draws in once; a turning ring only on a stage that is really working (not "Choose a player") | 200 to 220ms; ring 900ms linear |
| Upload | Drop zone scales to 1.01 on drag-over; the progress bar and the player picker rise in once | 160 to 240ms |

The POV clip no longer transitions `width` (a layout property); the swap FLIP replaces it. Under reduced motion, the FLIPs, the fade and the rise are skipped, and press scales are removed.

## Demo polish (owner, 1 Dec 2026)

Asked for the 9 Dec demo: slide transitions, live loading and a premium feel. CSS at the end of `pages.css`, all inside `prefers-reduced-motion: no-preference`.

| Animation | How | Duration and ease |
|---|---|---|
| Page entrance | `.shell > .main` rises 10px and fades in once on mount; the Studio only fades (the radar must not measure a moved stage) | 520ms `--ease-spring` / 370ms `--ease-out` |
| Skeletons | Shown after 150ms so quick loads never flash; a white sheen crosses each shape (fainter on the dark stage) | 1.6s `--ease-in-out` loop |
| Studio on click | `app/studio/[matchId]/loading.tsx` shows the Studio silhouettes as soon as a match is clicked | — |
| Coach thinking line | Text shimmer while the model works | 2.2s linear loop |
| Coach composer | FLIP between the middle (empty) and the bottom (thread) | 520ms spring |
| Coach turns | Your question slides in from the right; the answer resolves from a 4px blur when it lands; a view opened from the sidebar rises | 520ms |
| Coach sidebar | Skeleton rows while loading; a newly saved question drops in at the top | 520ms spring |
| Match card to Studio | View Transitions API (`lib/viewTransition.ts`): the card's map grows into the radar stage, the rest cross-fades; plain link for new-tab clicks, reduced motion and browsers without the API. The page freezes at most 700ms waiting for the route | 520ms spring; root 260ms |
| Match card hover | The map peeks 6px up out of the folder (pointer only) | 520ms spring |

Loops are only for something really in progress.

**Where motion is left out on purpose:** the nav and tab bubbles already slide (PillBubble); tables, Progress rows and settings appear without entrances; library cards are not staggered; nothing counts up; keyboard actions stay instant.
