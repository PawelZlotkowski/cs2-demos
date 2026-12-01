---
map: all
side: any
topic: economy
source: own notes
license: CC-BY-4.0
lang: en
review: source-reviewed
---

# Economy

Competitive (MR12) money values read from the shipped game files and Valve's release notes. Each card that holds numbers says when they were checked.

## How much money do we start with and what is the cap?

Keywords: start money, starting money, money cap, max money, half, MR12, ile kasy na start, kasa na początku, kasa na poczatku, limit kasy, maksymalna kasa, połowa, polowa
Every player starts each half with $800, and nobody can hold more than $16,000. A regulation match is 24 rounds, 12 per half, and Valve's MR12 announcement (31 August 2023) adds a 6-round overtime on a tie. Because money resets at the half, the last round of a half is a free force: nothing saved carries over. The buy menu has shown the minimum money you are guaranteed next round since 25 April 2024, so check it before deciding to save. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1698883200

## How much does a team get for winning a round?

Keywords: round win money, win reward, elimination, bomb exploded, defuse win, time ran out, ile za wygraną, ile za wygrana, kasa za rundę, kasa za runde, nagroda za wygraną
Each player on the winning team receives $3,250 for a win by elimination or, for CTs, by the time running out. A win by the bomb exploding (Terrorists) or by a defuse (Counter-Terrorists) pays $3,500. These are team awards paid to every player, alive or dead, on top of any kill or objective rewards. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg

## How does the loss bonus work?

Keywords: loss bonus, money after losing, losing streak, loss meter, ile kasy po przegranej, pieniądze, pieniadze, bonus za przegraną, bonus za przegrana, seria porażek, eko
A losing team is paid from a base of $1,400 plus $500 per step of the loss counter, capped at four steps ($3,400). The counter starts each half at 1, so the first loss already pays $1,900. A win steps the counter down by one rather than resetting it. This is the engine default (mp_starting_losses 1, mp_consecutive_loss_aversion 1, mp_consecutive_loss_max 4) and the competitive config does not override it; several guides wrongly say a win resets the bonus to $1,400. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg, https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt

## How much money do we get if we lose again?

Keywords: lose again, consecutive losses, lost pistol, second loss, ile dostaniemy jak przegramy, znowu przegramy, przegrana pistoletówka, przegrana pistoletowka, loss bonus
With the engine default, consecutive losses in a half pay $1,900, $2,400, $2,900 and then $3,400, which is the cap. A team that wins the pistol round and loses the next gets $1,400, because the win stepped the counter down to zero. A team on the cap that wins one round and then loses again gets $2,900, not $1,400. Kills, plants and the CT elimination award come on top. Check the buy menu's guaranteed-money figure in game if in doubt. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt, https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg

## How much money for planting or defusing the bomb?

Keywords: plant money, defuse money, bomb planted, planted but defused, ile kasy za podłożenie, ile kasy za podlozenie, za plant, za rozbrojenie, kasa za bombę, kasa za bombe
The player who plants gets $300 and the player who defuses gets $300. If the Terrorists plant but lose the round to a defuse, each Terrorist also gets a $600 team award on top of the loss bonus; Valve cut this from $800 on 23 May 2024, and some 2025 and 2026 guides still print the old figure. A plant in a lost round therefore matters for the next buy. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000

## How much money do I get per kill?

Keywords: kill reward, money per kill, SMG kill, shotgun kill, AWP kill, knife kill, ile kasy za fraga, ile za killa, kasa za zabójstwo, kasa za zabojstwo, nagroda za kill
Kill rewards depend on the weapon: knife $1,500; Nova, MAG-7 and Sawed-Off $900; XM1014 and the SMGs MAC-10, MP9, MP7, MP5-SD, UMP-45 and PP-Bizon $600; P90, every pistol, rifles, SSG 08, auto-snipers, machine guns and grenades $300; AWP and Zeus $100. Killing a teammate costs $300. On 25 April 2024 Valve raised the Zeus from $0 and the CZ75-Auto from $100, and cut the XM1014 from $900. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000

## Do CTs get money for killing Terrorists?

Keywords: CT award, per kill team award, CT economy, CT broke, CT kasa, kasa dla CT, za zabitego T, czemu CT nie ma kasy
Since 16 July 2025, in Competitive modes the Counter-Terrorist team receives a $50 team award for each Terrorist eliminated in a round. It comes on top of the individual kill reward, so a CT side that trades well while losing still rebuilds money a little faster. It does not replace saving: CT full buys cost more than T buys. Numbers checked 1 December 2026.
Sources: https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1759276800, https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt

## How much do rifles, the AWP and SMGs cost?

Keywords: weapon prices, rifle price, AK price, M4 price, AWP price, FAMAS, Galil, ile kosztuje AK, ile kosztuje AWP, cena broni, ceny broni, ile kosztuje emka
Rifles: Galil AR $1,800, FAMAS $1,950, AK-47 $2,700, M4A4 and M4A1-S $2,900, SG 553 $3,000, AUG $3,300. Snipers: SSG 08 $1,700, AWP $4,750. SMGs: MAC-10 $1,050, UMP-45 $1,200, MP9 $1,250, PP-Bizon $1,300, MP7 and MP5-SD $1,400, P90 $2,350. Pistols: Glock-18, USP-S and P2000 $200, P250 $300, Five-SeveN, Tec-9 and CZ75-Auto $500, Desert Eagle $700. The M4A4 went from $3,100 to $3,000 (23 May 2024) and to $2,900 (28 January 2025), when the FAMAS dropped to $1,950. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600

## How much do armour, the kit and grenades cost?

Keywords: armour price, armor, kevlar, helmet, defuse kit, grenade prices, ile kosztuje kamizelka, kevlar i hełm, kevlar i helm, ile kosztuje kit, def, ceny granatów, ceny granatow, flesz, smoke, molo
Kevlar costs $650 and Kevlar with a helmet $1,000; the defuse kit $400; the Zeus x27 $200. Grenades: decoy $50, flashbang $200, smoke $300, HE $300, molotov $400, incendiary $500. The incendiary was cut from $600 to $500 on 23 May 2024. Full utility therefore costs $1,100 on T (smoke, two flashes, molotov) and $1,200 on CT (incendiary instead). Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata, https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000

## How much money do I need for a full buy?

Keywords: full buy, how much to buy, enough money, is 3k enough, ile kasy na full buy, czy 3k wystarczy, ile trzeba na zakup, pełny zakup, pelny zakup
At current prices an AK-47, Kevlar with helmet and full T utility add up to $4,800. An M4, Kevlar with helmet, full CT utility and a kit add up to $5,500. Below those sums you trade utility or the kit for the rifle, which is often fine. Plan the next round too: if a loss would leave you short of a full buy, the team may be better saving now. These totals are sums of the game-file prices. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata

## What should I buy on the pistol round?

Keywords: pistol round, first round buy, what to buy pistol, co kupić na pistoletówce, co kupic na pistoletowce, runda pistoletowa, pistoletówka, kevlar na pistolu
Everyone starts with $800. Kevlar ($650) is the most reliable buy for most players. Others take a better pistol or utility instead, such as a P250 with a flash or a smoke. On CT, someone should carry a kit ($400) so a planted bomb can be defused, and a smoke helps the retake. Buy so the team covers armour, utility and a kit between you rather than five identical loadouts. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata, https://community.skin.club/pl/artykuly/pistol-round-in-cs2

## When do we full buy, force, half-buy or eco?

Keywords: force buy, eco, half buy, full buy, save, when to force, kiedy force, kiedy robić force, kiedy robic force, eko, forcebuy, half-buy, oszczędzanie, oszczedzanie
A full buy means rifles, armour and utility for everyone. An eco spends little so the next round is a full buy. A half-buy spends some but keeps enough for the next full buy. A force spends everything because this round matters more than the next. Force when it is the last round of a half, when the enemy buy is weak, or when saving would still not give a real buy next round. Agree the call as a team before buying; mixed buys lose both rounds.
Sources: https://prosettings.net/blog/cs2-economy-guide/, https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2

## What do we buy in round two after winning the pistol?

Keywords: second round, won pistol, anti-eco, bonus round, druga runda, wygrana pistoletówka, wygrana pistoletowka, antyeko, co kupić po wygranym pistolu
After winning the pistol round you can afford SMGs or shotguns with armour. They suit an anti-eco because most of them (not the P90) pay $600 or more per kill and the enemy is usually on pistols. If the loser planted in round one, expect a force and respect it. Hold together, fight at range where you out-gun pistols and keep a crossfire. If you also win round two, many teams keep the SMGs for a third "bonus" round. Numbers checked 1 December 2026.
Sources: https://dignitas.gg/articles/cs2-economy-tips-managing-money-for-competitive-wins, https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2, https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata

## What do we buy in round two after losing the pistol?

Keywords: lost pistol, second round, eco after pistol, force round two, co kupować w drugiej rundzie, co kupowac w drugiej rundzie, po przegranej pistoletówce, po przegranej pistoletowce, eko
Losing the pistol round pays $1,900 by the engine default, plus any kills and a plant. Most teams save (eco) in round two so that round three is a full buy. A force in round two is reasonable when the team kept armour or weapons, planted, or the opponent is weak; then buy together, for example armour with cheap SMGs or pistols. A half-team force wastes money: either all force or all save. Numbers checked 1 December 2026.
Sources: https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg, https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2

## Should I drop a weapon for a teammate?

Keywords: drop, drop a rifle, team money, need, buy for teammate, dropnąć, dropnac, dropnij, kupić koledze, kupic koledze, rzucić broń, rzucic bron
Treat the team's money as shared. If you have well over a full buy and a teammate cannot afford a rifle, buying one and dropping it usually beats buying extra utility for yourself. Ask early in freeze time so the drop does not delay the round. In solo queue, offer the drop on mic or in chat; strangers rarely ask. A purchase can be sold back in the buy menu until it is dropped or used, so a mistaken buy can be undone.
Sources: https://prosettings.net/blog/cs2-guide-for-beginners/, https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg

## What has changed in the economy since CS2 launched?

Keywords: economy changes, patch, update, old prices, outdated guide, zmiany w ekonomii, aktualizacja, patch, stare ceny, nieaktualny poradnik
Valve's release notes list these changes. 25 April 2024: Zeus kill reward $0 to $100, CZ75-Auto $100 to $300, XM1014 $900 to $600. 23 May 2024: plant-but-defused award $800 to $600, M4A4 $3,100 to $3,000, incendiary $600 to $500. 28 January 2025: M4A4 to $2,900, FAMAS to $1,950. 16 July 2025: CTs get $50 per Terrorist eliminated. 21 January 2026: MP7, MP5-SD and PP-Bizon $100 cheaper. 22 September 2026: the grenade carry limit also caps grenade purchases. Guides older than these dates may quote old values. Numbers checked 1 December 2026.
Sources: https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements, https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata

## How do I read the enemy economy?

Keywords: enemy economy, enemy money, anti-eco, expect force, read eco, kasa przeciwnika, ekonomia przeciwnika, czy oni mają kasę, czy oni maja kase, force przeciwnika
Before buying, estimate what the enemy can afford: their last buy, who survived with weapons, whether they planted, and how many rounds they have lost in a row. Survivors carry weapons into the next round, so a lost round with three saved rifles is not an eco. A team on a long losing streak gets close to the loss-bonus cap and will often buy together. Against a likely force, do not stand alone in close-range spots where SMGs and shotguns win.
Sources: https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2, https://prosettings.net/blog/cs2-economy-guide/
