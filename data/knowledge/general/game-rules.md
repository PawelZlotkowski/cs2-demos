---
map: all
side: any
topic: game_rules
source: own notes
license: CC-BY-4.0
lang: en
review: source-reviewed
---

# Game rules

Competitive timers, limits and mechanics, from the shipped game files and Valve's release notes. Values without a primary source are given as approximate with the source named, or left out.

## How long are the round, freeze time and buy time?

Keywords: round time, round timer, freeze time, buy time, how long is a round, ile trwa runda, czas rundy, freeze time, czas na zakup, ile czasu na kupno
A competitive round lasts 1:55 (1.92 minutes) after a freeze time of 15 seconds, during which you can buy but not move. The buy time is 20 seconds. Once the bomb is planted the round clock is replaced by the bomb timer. A match is 24 rounds in regulation. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg

## How long is the bomb timer and can I defuse in time?

Keywords: bomb timer, C4 timer, defuse time, kit, can I defuse, ile sekund ma bomba, ile trwa bomba, czy zdążę rozbroić, czy zdaze rozbroic, rozbrajanie, kit, def
The bomb explodes 40 seconds after the plant (engine default mp_c4timer, not overridden in competitive). Defuse times are not in the game files; csdb.gg's guide gives about 10 seconds without a kit and about 5 with one, so start a kitless defuse only with clearly more time left. Since 14 October 2025, leaving a defuse lowers your weapon and delays firing by 150 ms and you cannot scope, so stopping a defuse to fight is slower than it was. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt, https://csdb.gg/guides/how-to-defuse-cs2/, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1775001600

## How many grenades can I carry and buy?

Keywords: grenade limit, how many nades, how many flashes, ile granatów można mieć, ile granatow mozna miec, limit granatów, ile flashy, ile fleszy, nade limit
You can carry four grenades in total, at most two of them flashbangs and one of each other type. Since 22 September 2026 the same total also caps how many grenades you may buy in one round, so you can no longer buy extra grenades to drop for teammates beyond it. When you die, all your grenades drop with your best gun and the defuse kit. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg, https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1790121600

## How long does a molotov burn and how much does fire hurt?

Keywords: molotov, incendiary, fire, burn time, fire damage, ile pali się molo, ile pali sie molo, molotov, mołotow, molotow, molo, ogień, ogien, zapalający
Each flame of a molotov lives about 7 seconds on average and each flame of an incendiary about 5.5 seconds (game-file averages, so the visible fire can end a little earlier or later). Standing in fire deals 40 damage per second. The incendiary got a shorter, smaller fire when its price fell on 23 May 2024 and was made to spread faster on 16 July 2025. A smoke grenade puts fire out. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1759276800

## How long do smokes and flashes last?

Keywords: smoke duration, how long is a smoke, flash duration, ile trwa smoke, ile trwa smok, ile trwa dym, ile trwa flesz, ile oślepia flash, ile oslepia flash
Valve publishes no smoke or flash duration and the game files hold none, and guide sites disagree on the smoke, so treat any figure you read as approximate and watch the smoke fade in your own demos. Two smoke rules are confirmed: since 28 October 2024 an HE grenade exploding inside a smoke clears the smoke screen for players inside its range, and since 20 July 2026 the bomb explosion also interacts with smokes and fire. Turning away from a flash reduces how long you are blinded.
Sources: https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600, https://csdb.gg/guides/grenade-guide/

## How does reloading work now?

Keywords: reload, silent reload, magazine, ammo, unscope sound, przeładowanie, przeladowanie, reload, cichy reload, amunicja, magazynek
Since 18 March 2026, reloading a magazine-fed weapon throws away the bullets left in the magazine and takes a full one from your reserve, so reloading after two shots costs you real ammunition. Since 22 September 2026, holding the reload key reloads silently but much more slowly, and un-scoping a sniper rifle no longer makes a sound. Reload behind cover, and count shots in a clutch: an enemy reload is now quieter.
Sources: https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1773878400, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1790121600

## Can I still use jump-throw and null binds?

Keywords: jump throw bind, null bind, snap tap, binds, jumpthrow, bind na jump throw, null bind, snap tap, bindy
Since 19 August 2024, binds that combine more than one movement or attack action are ignored by default, which removes null binds and jump-throw binds, and Valve's official servers act against hardware that automates counter-strafing (for example Snap Tap modes). Jump-throws are now a skill: the game confirms a correct one with a sound that nearby players can hear, and the grenade preview shows the jump-throw result. Practise your jump-throw lineups by hand in a private server.
Sources: https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600

## How does bomb damage work now?

Keywords: bomb damage, C4 damage, explosion, survive the bomb, obrażenia od bomby, obrazenia od bomby, wybuch bomby, czy przeżyję bombę, czy przezyje bombe
Bomb damage was rebuilt for every official defusal map on 8 July 2026. The blast spreads out from the bombsite, weakens around corners and does not pass through walls, so cover now matters when you run from a bomb you cannot defuse. Since 20 July 2026 your health bar previews the expected damage once the bomb is audible. Use that preview to decide whether to keep saving or to move further away.
Sources: https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1784592000

## What drops when I die and can I hurt teammates?

Keywords: drop on death, friendly fire, team damage, teamkill, co wypada po śmierci, co wypada po smierci, friendly fire, team damage, raniłem kolegę
When you die you drop your best gun, all your grenades and your defuse kit, which is why saving and dying in the open both hand the enemy equipment. Friendly fire is on in competitive: bullets deal reduced damage to teammates, grenades and fire much more, and your own grenades hurt you in full. Killing a teammate also costs money. Throw molotovs and HE grenades where teammates will not walk.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg
