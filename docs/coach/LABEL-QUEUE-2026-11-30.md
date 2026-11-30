# Clips to label, per detector

**The clip labeller now builds this queue itself** (Label queue panel, see [LABEL-TOOL](../LABEL-TOOL.md)), from whichever players are prepared in it. The list below is the first hand-built version from 30 November and is kept as a record; its picks and evidence names differ slightly from the labeller's.

30 November 2026. Generated from the eight Ancient and Anubis matches of one player (seven from `demos/`, one from the labeller) with detector policy `local-v1.4` plus the four legacy detectors. Player names are left out on purpose.

**First pass** rows are one clip per finding type. Times are the round clock. Round numbers come from the current parser; a match the labeller parsed before 20 November may number rounds one higher, so match clips by tick there. Moments already reviewed in `data/labels/pawel-notes-2026-11-30.json` are skipped.

| # | Pass | Type | Match | Split | Round | Time | Tick | Why this clip | Key numbers | Question to answer |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | first | `candidate.unflagged_death` | anb-005 (Anubis) | train | 13 | 0:47 | 81526 | crosshair farthest from the killer 1 s before | aimOffsetDeg1s 155.0, aimOffsetDeg05s 135.0, speedAvgUps1s 193, killerDistanceM 10.7, teammatesAlive 2, enemiesAlive 2 | No detector flags this death. Mistake or not? If yes, name it. |
| 2 | second | `candidate.unflagged_death` | anb-021 (Anubis) | train | 18 | 1:00 | 112885 | crosshair already on the killer | aimOffsetDeg1s 0.8, aimOffsetDeg05s 15.6, speedAvgUps1s 171, killerDistanceM 25.6, teammatesAlive 2, enemiesAlive 2 | No detector flags this death. Mistake or not? If yes, name it. |
| 3 | second | `candidate.unflagged_death` | 1-07a052a0 (Anubis) | not in manifest | 5 | 0:15 | 34438 | middle | aimOffsetDeg1s 18.9, aimOffsetDeg05s 4.5, speedAvgUps1s 45, killerDistanceM 10.5, teammatesAlive 4, enemiesAlive 4 | No detector flags this death. Mistake or not? If yes, name it. |
| 4 | second | `candidate.unflagged_death` | anb-012 (Anubis) | train | 15 | 0:22 | 92664 | fastest movement before the death | aimOffsetDeg1s 40.8, aimOffsetDeg05s 137.6, speedAvgUps1s 244, killerDistanceM 5.6, teammatesAlive 4, enemiesAlive 3 | No detector flags this death. Mistake or not? If yes, name it. |
| 5 | second | `candidate.unflagged_death` | anb-012 (Anubis) | train | 18 | 0:12 | 110050 | fastest movement before the death | aimOffsetDeg1s 8.9, aimOffsetDeg05s 23.5, speedAvgUps1s 231, killerDistanceM 11.0, teammatesAlive 3, enemiesAlive 5 | No detector flags this death. Mistake or not? If yes, name it. |
| 6 | first | `opening_duel.lost` | anb-021 (Anubis) | train | 13 | 0:23 | 81793 | crosshair farthest from the killer 1 s before | distanceM 10.4, aimOffsetDeg1s 35.7, aimOffsetDeg05s 8.0, speedAvgUps1s 110, killerDistanceM 10.4 | Why was it lost: crosshair, peek, position, or simply out-aimed? |
| 7 | second | `opening_duel.lost` | anb-011 (Anubis) | train | 5 | 0:08 | 28602 | crosshair already on the killer | distanceM 32.5, aimOffsetDeg1s 3.7, aimOffsetDeg05s 1.6, speedAvgUps1s 182, killerDistanceM 32.5 | Why was it lost: crosshair, peek, position, or simply out-aimed? |
| 8 | second | `opening_duel.lost` | 1-07a052a0 (Anubis) | not in manifest | 9 | 0:10 | 56227 | middle | distanceM 19.3, aimOffsetDeg1s 8.7, aimOffsetDeg05s 1.8, speedAvgUps1s 88, killerDistanceM 19.3 | Why was it lost: crosshair, peek, position, or simply out-aimed? |
| 9 | first | `unused_utility` | anb-011 (Anubis) | train | 8 | 0:57 | 48502 | highest severity | grenadesUnused 4, timeAliveS 57.8, aimOffsetDeg1s 9.0, aimOffsetDeg05s 7.1, speedAvgUps1s 100, killerDistanceM 15.7 | Could a grenade have changed this fight? What really killed you? |
| 10 | second | `unused_utility` | anb-014 (Anubis) | train | 17 | 0:39 | 105069 | lowest severity | grenadesUnused 1, timeAliveS 39.8, aimOffsetDeg1s 29.4, aimOffsetDeg05s 9.7, speedAvgUps1s 164, killerDistanceM 9.8 | Could a grenade have changed this fight? What really killed you? |
| 11 | second | `unused_utility` | anb-012 (Anubis) | train | 17 | 1:14 | 104996 | middle | grenadesUnused 2, timeAliveS 74.1, aimOffsetDeg1s 38.9, aimOffsetDeg05s 50.4, speedAvgUps1s 112, killerDistanceM 11.5 | Could a grenade have changed this fight? What really killed you? |
| 12 | first | `dry_peek` | anb-012 (Anubis) | train | 12 | 0:23 | 74916 | highest severity | timeToDeathS 0.5, damageToKiller 0, supportUtility 0, distanceToKillerM 17.0, aimOffsetDeg1s 1.9, aimOffsetDeg05s 2.1, speedAvgUps1s 43, killerDistanceM 17.0 | Did you peek dry, or were you caught? Would a flash or a teammate have changed it? |
| 13 | second | `dry_peek` | anb-014 (Anubis) | train | 16 | 0:29 | 99206 | lowest severity | timeToDeathS 0.98, damageToKiller 27, supportUtility 0, distanceToKillerM 16.3, aimOffsetDeg1s 1.4, aimOffsetDeg05s 1.6, speedAvgUps1s 29, killerDistanceM 16.3 | Did you peek dry, or were you caught? Would a flash or a teammate have changed it? |
| 14 | second | `dry_peek` | anb-005 (Anubis) | train | 19 | 0:27 | 116261 | middle | timeToDeathS 0.7, damageToKiller 0, supportUtility 0, distanceToKillerM 23.7, aimOffsetDeg1s 6.6, aimOffsetDeg05s 0.6, speedAvgUps1s 41, killerDistanceM 23.7 | Did you peek dry, or were you caught? Would a flash or a teammate have changed it? |
| 15 | first | `dry_peek.instant` | anb-012 (Anubis) | train | 7 | 0:58 | 41872 | highest severity | timeToDeathS 0.0, damageToKiller 0, supportUtility 0, distanceToKillerM 6.7, aimOffsetDeg1s 3.6, aimOffsetDeg05s 0.4, speedAvgUps1s 117, killerDistanceM 6.6 | Instant death: your peek, or no chance to react? |
| 16 | second | `dry_peek.instant` | anb-005 (Anubis) | train | 2 | 0:24 | 10693 | lowest severity | timeToDeathS 0.47, damageToKiller 17, supportUtility 0, distanceToKillerM 4.3, aimOffsetDeg1s 4.9, aimOffsetDeg05s 0.4, speedAvgUps1s 214, killerDistanceM 4.3 | Instant death: your peek, or no chance to react? |
| 17 | second | `dry_peek.instant` | anb-014 (Anubis) | train | 8 | 1:07 | 52052 | middle | timeToDeathS 0.12, damageToKiller 0, supportUtility 0, distanceToKillerM 24.0, aimOffsetDeg1s 3.2, aimOffsetDeg05s 0.3, speedAvgUps1s 122, killerDistanceM 24.0 | Instant death: your peek, or no chance to react? |
| 18 | first | `untraded_death.not_traded` | anc-002 (Ancient) | train | 5 | 0:13 | 25112 | highest severity | teammateDistanceM 1.03, observedWindowS 5.0, damageToKiller 25 | Was this trade yours to make from where you stood? |
| 19 | second | `untraded_death.not_traded` | anb-014 (Anubis) | train | 1 | 0:22 | 6459 | lowest severity | teammateDistanceM 4.38, observedWindowS 5.0, damageToKiller 0 | Was this trade yours to make from where you stood? |
| 20 | first | `untraded_death.player_died` | anb-012 (Anubis) | train | 6 | 0:54 | 36305 | highest severity | teammateDistanceM 3.3, observedWindowS 0.922, damageToKiller 41, aimOffsetDeg1s 7.5, aimOffsetDeg05s 14.6, speedAvgUps1s 46, killerDistanceM 27.7 | Could you have traded before you died? |
| 21 | second | `untraded_death.player_died` | anb-005 (Anubis) | train | 18 | 0:31 | 111838 | lowest severity | teammateDistanceM 1.93, observedWindowS 1.406, damageToKiller 0 | Could you have traded before you died? |
| 22 | first | `shot_while_moving.review` | anb-021 (Anubis) | train | 21 | 1:09 | 142067 | highest severity | shots 2, movingShots 2, speedUps 142, accurateSpeedUps 73, burstStartS 69.734, burstEndS 69.844, combatEvents 2 | Did moving while shooting cost the fight? |
| 23 | second | `shot_while_moving.review` | 1-07a052a0 (Anubis) | not in manifest | 6 | 1:11 | 44336 | lowest severity | shots 4, movingShots 2, speedUps 173, accurateSpeedUps 73, burstStartS 71.797, burstEndS 72.094, combatEvents 5 | Did moving while shooting cost the fight? |
| 24 | second | `shot_while_moving.review` | anb-005 (Anubis) | train | 5 | 0:49 | 29480 | middle | shots 4, movingShots 3, speedUps 225, accurateSpeedUps 76, burstStartS 49.734, burstEndS 50.031, combatEvents 2 | Did moving while shooting cost the fight? |
| 25 | first | `team_flash` | anb-012 (Anubis) | train | 13 | 0:18 | 78964 | costly or longest blind | teammatesBlinded 1, selfBlinded 0, enemiesBlinded 1, longestBlindS 4.0, damageWhileBlind 100 | Did the flash cost anything? Mistake or fine? |
| 26 | second | `team_flash` | anb-005 (Anubis) | train | 23 | 0:32 | 148681 | shortest blind | teammatesBlinded 1, selfBlinded 0, enemiesBlinded 0, longestBlindS 1.8, damageWhileBlind 0 | Did the flash cost anything? Mistake or fine? |
| 27 | second | `team_flash` | anc-002 (Ancient) | train | 20 | 0:30 | 117987 | middle | teammatesBlinded 1, selfBlinded 1, enemiesBlinded 2, longestBlindS 4.0, damageWhileBlind 0 | Did the flash cost anything? Mistake or fine? |
| 28 | first | `team_flash.self` | anb-012 (Anubis) | train | 7 | 0:08 | 38696 | costly or longest blind | teammatesBlinded 0, selfBlinded 1, enemiesBlinded 0, longestBlindS 5.1, damageWhileBlind 0 | Did blinding yourself cost anything? |
| 29 | second | `team_flash.self` | anb-021 (Anubis) | train | 19 | 0:47 | 126649 | shortest blind | teammatesBlinded 0, selfBlinded 1, enemiesBlinded 1, longestBlindS 1.9, damageWhileBlind 0 | Did blinding yourself cost anything? |
| 30 | first | `late_rotation` | anb-014 (Anubis) | train | 18 | 0:36 | 110240 | highest severity | site B site, teamMedianArrivalS 2.3, delayS 25.8, arrived yes, arrivalS 28.0 | Should you have rotated sooner, or were you holding on purpose? |
| 31 | second | `late_rotation` | anc-002 (Ancient) | train | 11 | 0:57 | 69704 | lowest severity | site B site, teamMedianArrivalS 22.8, delayS 5.5, arrived yes, arrivalS 28.3 | Should you have rotated sooner, or were you holding on purpose? |
| 32 | first | `late_rotation.never` | anb-005 (Anubis) | train | 3 | 0:38 | 15088 | highest severity | site B site, teamMedianArrivalS 10.3, delayS 30.7, arrived no | Should you have gone to the site at all? |
| 33 | second | `late_rotation.never` | anb-005 (Anubis) | train | 4 | 1:29 | 24175 | lowest severity | site B site, teamMedianArrivalS 20.6, delayS 11.1, arrived no | Should you have gone to the site at all? |
| 34 | first | `repeated_death_zone` | anb-005 (Anubis) | train | 23 | 0:52 | 149936 | highest severity | deathsInZone 5, rounds 8, 10, 16, 21, 23, aimOffsetDeg1s 20.7, aimOffsetDeg05s 10.9, speedAvgUps1s 7, killerDistanceM 6.3 | The same mistake each time, or only the same place? |
| 35 | second | `repeated_death_zone` | 1-9d7763b5 (Ancient) | train (labeller) | 12 | 0:35 | 73203 | lowest severity | deathsInZone 3, rounds 6, 10, 12, aimOffsetDeg1s 29.0, aimOffsetDeg05s 28.0, speedAvgUps1s 86, killerDistanceM 2.6 | The same mistake each time, or only the same place? |
| 36 | second | `repeated_death_zone` | anc-002 (Ancient) | train | 17 | 0:23 | 101599 | middle | deathsInZone 3, rounds 4, 5, 17, aimOffsetDeg1s 40.6, aimOffsetDeg05s 3.0, speedAvgUps1s 141, killerDistanceM 17.9 | The same mistake each time, or only the same place? |
| 37 | first | `economy_mismatch.forced_on_save` | anb-012 (Anubis) | train | 6 | 0:00 | 32829 | highest severity | equipValue 5250, teamMedianEquip 600, balance 3600 | An agreed buy, or out of step with the team? |
| 38 | first | `candidate.revenge_kill` | anb-012 (Anubis) | train | 17 | 0:33 | 102420 | fast but far: tests the 15 m limit | tradeTimeS 2.5, teammateDistanceM 15.5 | Outside the 3 s / 15 m rule. Is it still a trade kill for you? |
| 39 | second | `candidate.revenge_kill` | anb-014 (Anubis) | train | 15 | 0:55 | 93703 | fast but far: tests the 15 m limit | tradeTimeS 1.5, teammateDistanceM 25.2 | Outside the 3 s / 15 m rule. Is it still a trade kill for you? |
| 40 | second | `candidate.revenge_kill` | 1-07a052a0 (Anubis) | not in manifest | 12 | 1:11 | 84298 | close but slow: tests the 3 s limit | tradeTimeS 3.0, teammateDistanceM 12.6 | Outside the 3 s / 15 m rule. Is it still a trade kill for you? |
| 41 | second | `candidate.revenge_kill` | anb-005 (Anubis) | train | 20 | 0:28 | 122340 | close but slow: tests the 3 s limit | tradeTimeS 4.4, teammateDistanceM 2.9 | Outside the 3 s / 15 m rule. Is it still a trade kill for you? |
| 42 | first | `good_plays.trade_kill` | anb-014 (Anubis) | train | 11 | 0:13 | 68489 | slowest trade inside the rule | tradeTimeS 2.5, teammateDistanceM 5.16 | Is this a trade kill for you? |
| 43 | second | `good_plays.trade_kill` | anc-002 (Ancient) | train | 12 | 1:02 | 75809 | farthest trade inside the rule | tradeTimeS 1.0, teammateDistanceM 8.03 | Is this a trade kill for you? |
| 44 | first | `good_plays.multi_kill` | anb-014 (Anubis) | train | 11 | 0:58 | 71402 | kills most spread out | kills 3, spanS 45.5 | One play or separate kills? What made it good: position, utility, aim? |
| 45 | second | `good_plays.multi_kill` | anb-021 (Anubis) | train | 4 | 0:13 | 24003 | tightest burst | kills 3, spanS 1.3 | One play or separate kills? What made it good: position, utility, aim? |
| 46 | second | `good_plays.multi_kill` | anc-002 (Ancient) | train | 20 | 0:35 | 118346 | middle | kills 3, spanS 13.1 | One play or separate kills? What made it good: position, utility, aim? |
| 47 | first | `good_plays.entry_kill` | anb-021 (Anubis) | train | 20 | 0:15 | 133048 | highest severity |  | Worth showing? What made it good? |
| 48 | second | `good_plays.entry_kill` | anb-005 (Anubis) | train | 22 | 0:09 | 142125 | lowest severity |  | Worth showing? What made it good? |
| 49 | first | `opening_duel.won` | anb-005 (Anubis) | train | 7 | 0:29 | 38228 | longest range | distanceM 39.4 | Worth showing alone, or only with what followed? |
| 50 | second | `opening_duel.won` | anb-011 (Anubis) | train | 9 | 0:18 | 52365 | closest range | distanceM 4.1 | Worth showing alone, or only with what followed? |
| 51 | first | `good_plays.clutch` | anb-021 (Anubis) | train | 3 | 1:21 | 20693 | highest severity | enemiesAlive 1, killsInClutch 1 | Worth showing? What won it? |
| 52 | second | `good_plays.clutch` | anb-021 (Anubis) | train | 21 | 1:08 | 141957 | lowest severity | enemiesAlive 1, killsInClutch 1 | Worth showing? What won it? |
| 53 | first | `good_plays.flash_assist` | anb-012 (Anubis) | train | 19 | 0:32 | 116249 | highest severity |  | Worth showing? Was the flash planned? |
| 54 | first | `good_plays.utility_damage` | anb-005 (Anubis) | train | 6 | 0:09 | 31814 | highest severity | utilityDamage 133, enemiesHit 3 | Worth showing, or routine damage? |
| 55 | second | `good_plays.utility_damage` | anb-011 (Anubis) | train | 11 | 0:38 | 64909 | lowest severity | utilityDamage 42, enemiesHit 2 | Worth showing, or routine damage? |
| 56 | second | `good_plays.utility_damage` | anb-021 (Anubis) | train | 12 | 0:09 | 71411 | middle | utilityDamage 50, enemiesHit 1 | Worth showing, or routine damage? |

## Candidates per type

| Type | Moments found | In this queue |
|---|---|---|
| `candidate.unflagged_death` | 44 | 5 |
| `opening_duel.lost` | 11 | 3 |
| `unused_utility` | 18 | 3 |
| `dry_peek` | 10 | 3 |
| `dry_peek.instant` | 36 | 3 |
| `untraded_death.not_traded` | 2 | 2 |
| `untraded_death.player_died` | 6 | 2 |
| `shot_while_moving.review` | 11 | 3 |
| `team_flash` | 7 | 3 |
| `team_flash.self` | 2 | 2 |
| `late_rotation` | 5 | 2 |
| `late_rotation.never` | 2 | 2 |
| `repeated_death_zone` | 16 | 3 |
| `economy_mismatch.forced_on_save` | 1 | 1 |
| `candidate.revenge_kill` | 13 | 4 |
| `good_plays.trade_kill` | 10 | 2 |
| `good_plays.multi_kill` | 13 | 3 |
| `good_plays.entry_kill` | 7 | 2 |
| `opening_duel.won` | 18 | 2 |
| `good_plays.clutch` | 2 | 2 |
| `good_plays.flash_assist` | 1 | 1 |
| `good_plays.utility_damage` | 12 | 3 |
