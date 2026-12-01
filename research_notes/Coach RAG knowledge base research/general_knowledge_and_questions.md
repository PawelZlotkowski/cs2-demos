# Map-independent CS2 knowledge and the questions players ask a coach (state: 1 December 2026)

Method note (not a finding): pages were read through an automated fetch-and-summarise tool, so prose advice below is paraphrase of a paraphrase. The numbers in the economy and constants tables were additionally read straight from the raw text of the game files and of Valve's release-note feed with plain text filters (no summariser in between); those rows are marked **[raw]**. Reddit could not be opened at all (blocked for the fetch tool and for the built-in browser), and the web-search budget ran out part-way, so the question taxonomy leans on search-result listings, Steam forum titles and the FAQ/structure of coaching sites. Feed dates are UTC and can be one day later than the US date in Valve's title.

Source shorthand used in links: "Valve feed" = Valve's own release notes served by the Steam News API (same text as counter-strike.net/news/updates); "competitive cfg" and "weapons.vdata" = the shipped CS2 game files mirrored by the SteamTracking/GameTracking-CS2 repository.

## 1. Question taxonomy: what players ask coaches and communities

### Takeaway
Community questions cluster around (a) mechanics and aim, (b) "I am stuck, what do I practise", (c) "why did I die / what did I do wrong", and (d) teammates, solo queue and tilt; tactics questions (holding a site, entering, retakes, post-plant, buying) come next, and a large share of forum traffic (cheaters, VAC, Trust Factor, performance) is out of scope for a coach. I could collect only a small number of verbatim questions, so the frequency ranking below is a reasoned estimate, not a count.

### Cited Findings
Real questions and question themes
- A new player (coming from fighting games) asked which fundamentals to learn first, complained that searches return CS:GO material, and asked whether crouching is still a good habit; replies said to learn counter-strafing first, play deathmatch, learn angles/callouts, practise retakes, and watch WarOwl and NadeKing — [Steam discussion, 1 Sep 2024](https://steamcommunity.com/app/730/discussions/0/4765459117311684761)
- r/LearnCSGO themes visible in search listings (not opened): timing of medium/long flicks, first-shot accuracy and shorter bursts, DPI and mouse acceleration, whether deathmatch is worth it, plateaus in Premier or on FACEIT after hundreds or thousands of hours, where to stand after the plant, how to learn smokes, what to learn first (callouts or sound) — [r/LearnCSGO listing via mirror, search result](https://reddit.sudovanilla.org/r/LearnCSGO/new)
- Other r/LearnCSGO posts surfaced by search: a group that "can never push a site" on T side; a player who is lost in mid once the opening smokes fade and wants the "next step" after the opening; a thread on what to learn first — [r/LearnCSGO thread listing, search result](https://red.127.pp.ua/r/LearnCSGO/comments/1exn6ch/whats_the_first_thing_i_should_learn)
- A recurring r/LearnCSGO format invites players to say what they struggle with and post a demo for review; other posts ask for a demo review to get out of about 5k Premier, or describe losing a lot around FACEIT level 5 — [r/LearnCSGO thread, search result](https://reddit.birdcat.cafe/r/LearnCSGO/comments/1l5pnq1/what_do_you_struggle_with_drop_a_demo)
- Steam search for rank-up tips returns a player stuck at "Silver 1 on every map" despite a win streak, a "becoming better" thread, and a simple callout-system post, mixed with Trust Factor and cheating threads — [Steam discussions search](https://steamcommunity.com/app/730/discussions/search/?q=tips+rank+up&sort=time)
- Steam searches for "how to improve", "what should I buy" and aim help are dominated by VAC, cheater, cooldown, map-selection and performance complaints; only one title on the page was a real question (what a stat means) — [Steam discussions search](https://steamcommunity.com/app/730/discussions/search/?q=how+to+improve&sort=time)
- The front page of the general Steam forum showed no coaching questions at all (trading, VAC, textures, lag, team recruitment) — [Steam general discussions](https://steamcommunity.com/app/730/discussions/0/)
- Polish Steam threads: "jak wyjsc z silvera 2 w csgo" (2022), a "how to play CS2 better (4 tips)" thread (Mar 2024) and a "why? asking for expert advice" thread (Aug 2023) — [Steam discussions search, Polish](https://steamcommunity.com/app/730/discussions/search/?q=porady&sort=time)
- Polish Steam threads on "jak grać": "Jak grać z ruskimi?" (how to play with Russian-speaking teammates), plus complaints about cheaters, cooldowns and bans — [Steam discussions search, Polish](https://steamcommunity.com/app/730/discussions/search/?q=jak+grać&sort=time)
- Polish Steam threads on improving are mostly about Trust Factor ("jak poprawić trust facotr") and one titled simply "TRENOWANIE" (training) — [Steam discussions search, Polish](https://steamcommunity.com/app/730/discussions/search/?q=jak+się+poprawić&sort=time)

Questions that coaching products and guides are built around
- An improvement guide's FAQ asks: how long it takes to get better, whether aim training or game sense matters more, whether to play Premier or Competitive to improve, and how to stop tilting — [csdb.gg, reviewed 13 Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)
- An entry-fragging article's FAQ covers: what the entry's job is, whether the entry always goes first, how to practise alone, and why "I always die first" — [Refrag, 18 Oct 2025](https://refrag.gg/blog/4-of-the-worst-cs2-entry-fragging-mistakes-that-you-probably-make/)
- A commercial demo-review coach reports these mistake classes after each match: opening deaths, isolated or outnumbered fights, untradeable deaths (trading distance), misplayed man-advantage rounds (3v1, 2v1), dying while flashed and ineffective flashes, wrong weapon on a full buy or under-buying versus teammates, dying while moving / not counter-strafing, and deaths with the crosshair far from the killer — [Refrag Coach](https://refrag.gg/coach/)
- A long guide answers the single question "why do I die first": peeking alone, bad crosshair placement, shooting before stopping, re-peeking, fighting before utility lands, overextending, exposed positions without a fallback, ignoring enemy timings, rotating out of fear, tilt — [BoostRoom, 13 Jun 2026](https://boostroom.com/blog/how-to-stop-dying-first-in-cs2-positioning-timing-guide)
- A "why you're stuck" guide lists the complaints it expects: blaming teammates, over-peeking, not using utility, spraying at range, tilt, map-hopping, low crosshair, hero plays — [MetaBot, updated 28 Nov 2026](https://metabot.gg/en/cs2/guides/cs2-common-mistakes-how-to-rank-up)

### Inferences
Estimated frequency (A = most common, C = least). Basis: the listings above plus how coaching sites organise their content; no counts were possible.

| # | Group | Est. | Why it ranks there |
|---|---|---|---|
| 1 | Aim and mechanics (aim, spray, counter-strafe, crosshair placement, sensitivity) | A | Dominates r/LearnCSGO listings and beginner threads |
| 2 | Ranking up, plateaus, practice routine, "what do I learn first" | A | Present in every community source, including Polish |
| 3 | "Why did I die here / what did I do wrong" (demo-review questions) | A in a review app | The core of Refrag Coach and the demo-review threads |
| 4 | Teammates, solo queue, communication, tilt | A | Steam threads; guides devote sections to it |
| 5 | Utility: what to throw, how to learn smokes, flashing for teammates | B | Listed in r/LearnCSGO themes and all improvement guides |
| 6 | Economy and buying | B | Guides call it a silent low-rank mistake |
| 7 | T side: entering, executes, defaults, "what next after the opening" | B | Two of the few verbatim Reddit questions |
| 8 | CT side: holding a site, anchoring, rotating | B | Guide structure; first-death analysis |
| 9 | Trading and spacing | B | Top stat separating FACEIT 10 from 5–8 |
| 10 | Retakes and save-or-retake | B | Dedicated guides; official Retakes mode |
| 11 | Post-plant positioning | B | Explicit r/LearnCSGO theme |
| 12 | Clutches and man-advantage rounds | B/C | Dedicated guides; coach category |
| 13 | Roles (my role, lurk, AWP, IGL) | C | Guides exist, few direct questions seen |
| 14 | Anti-eco, eco and pistol rounds | C | Guides exist |
| 15 | Rules and numbers (timers, money, damage, "can I defuse in time") | C | Short factual lookups |
| 16 | Out of scope: cheaters, VAC, Trust Factor, cooldowns, FPS, skins | high volume | Most Steam forum traffic; the coach should decline briefly |

Example phrasings for retrieval tests. English lines marked (real) paraphrase or shorten a question found above; all others are constructed in the register of those sources. Polish lines marked (real) are thread titles quoted above; the rest are constructed, using attested vocabulary where it exists (flesz, smoki, eko, rotacja, BS, resp, kosa) and deliberately including forms without diacritics. Slang such as "trejd", "fejk", "klacz", "antyeko", "pistoletówka", "sejwować" and "bajtować" is used in a few lines because the brief lists it or it follows the attested pattern, but I could not source those spellings in a Counter-Strike context (see section 8 gaps); "molo", "flesz", "smoki", "eko", "rotować" and "rushować" are attested.

1. Aim and mechanics
- EN: "how do i stop missing the first bullet" · "is deathmatch actually worth it or am i wasting time" (real theme) · "my flicks at long range feel late" (real theme) · "how do I control ak spray" · "should i tap or spray at mid range" · "what is counter strafing and do i need it" · "where should my crosshair be when i walk around" · "is crouching when shooting bad" (real theme) · "what dpi should i use"
- PL: "jak cwiczyc aima" · "czemu nie trafiam pierwszych kul" · "jak kontrolować spray z AK" · "strzelać seriami czy tapować" · "co to jest counter strafe" · "gdzie trzymać celownik jak idę" · "czy kucanie przy strzelaniu to błąd"

2. Ranking up and practice
- EN: "stuck at 10k for months what am i doing wrong" · "silver 1 on every map and can't rank up" (real) · "what's the first thing I should learn" (real) · "how long until i get better" (real FAQ) · "aim training or game sense, which matters more" (real FAQ) · "premier or faceit to improve" · "give me a warmup routine" · "how many hours a day should i practice"
- PL: "jak wyjsc z silvera" (real) · "jak grać lepiej w cs2" (real) · "utknąłem na 10k, co robię źle" · "ile dziennie trenować" · "faceit czy premier żeby się poprawić" · "jaka rozgrzewka przed meczem" · "od czego zacząć naukę"

3. Why did I die here
- EN: "why did i die here" · "what did I do wrong this round" · "was that a bad peek" · "could I have won that 1v2" · "why do i always die first" (real FAQ) · "should i have waited for my teammate" · "was i too far forward" · "why didn't anyone trade me"
- PL: "czemu tu zginąłem" · "co zrobilem zle w tej rundzie" · "czy to był zły peek" · "mogłem wygrać to 1v2?" · "czemu zawsze ginę pierwszy" · "czemu nikt mnie nie strejdował" · "stałem za daleko z przodu?"

4. Teammates, solo queue, comms, tilt
- EN: "how do i win with randoms" · "my team doesn't talk what do i do" · "what should i call on mic" · "how to stop tilting" (real FAQ) · "is it my fault or my teammates" · "should i igl in soloq" · "how do I play with teammates who don't speak english"
- PL: "Jak grać z ruskimi?" (real) · "jak wygrywać z randomami" · "co mówić na mikro" · "drużyna nic nie gada, co robić" · "jak nie tiltować" · "czy warto prowadzić drużynę w solo q"

5. Utility
- EN: "which smokes do I need to learn" (real theme) · "how do i flash for my teammate without blinding him" · "when do i throw my molly" · "is HE worth buying" · "what's a pop flash" · "how many lineups should i know per map" · "what utility do i keep for retake"
- PL: "jakie smoki muszę znać" · "jak rzucić flesza koledze żeby go nie oślepić" · "kiedy rzucać molo" · "czy warto kupować granat" · "co to pop flash" · "ile lineupów na mapę" · "jakie granaty zostawić na retake"

6. Economy and buying
- EN: "what do i buy second round after we lose pistol" · "when do we force" · "should i buy if my team is saving" · "is 3k enough to buy" · "do i drop my teammate or buy util" · "armor or kit" · "why are we always broke on ct" · "how much do we get if we lose again"
- PL: "co kupować w drugiej rundzie po przegranej pistoletówce" · "kiedy robić force" · "kupować jak drużyna gra eko?" · "czy 3k wystarczy na zakup" · "dropnąć koledze czy kupić granaty" · "kamizelka czy kit" · "ile kasy dostaniemy jak znowu przegramy"

7. T side: entering and executing
- EN: "how to win on T side, we can never push a site" (real) · "what do i do after the smokes fade" (real) · "how do i entry" · "do i go first or wait for the flash" · "what's a default" · "when do we fake" · "what does the second guy do"
- PL: "jak wchodzić na BS" · "jak grać entry" · "iść pierwszy czy czekać na flesza" · "co to default" · "kiedy robić fejka" · "co robi drugi gracz przy wejściu" · "co robić jak smoki zejdą"

8. CT side: holding and rotating
- EN: "how do i hold a site alone" · "when should i rotate" · "they rush b every round what do i do" · "should i play close or far" · "is it ok to peek on ct" · "how do we set up a crossfire" · "i keep getting run over on site"
- PL: "jak trzymać BS samemu" · "kiedy rotować" · "co robić jak co rundę rushują B" · "grać blisko czy daleko" · "czy na CT można wychodzić" · "jak ustawić crossfire"

9. Trading and spacing
- EN: "how close should i be to my teammate" · "how do i trade" · "am i baiting" · "why can't i ever get the refrag" · "who peeks first" · "is it bad that i'm always last alive"
- PL: "jak trejdować" · "jak blisko stać kolegi" · "czy ja bajtuję" · "kto wychodzi pierwszy" · "czemu nie zdążam z trejdem"

10. Retakes and saving
- EN: "should we retake or save" · "how do we retake 3v3" · "do i tap the bomb" · "i always die first on retake" · "when is it right to save my rifle" · "is saving bad"
- PL: "retake czy save" · "jak grać retake 3 na 3" · "czy tapować bombę" · "kiedy sejwować broń" · "czy save to błąd"

11. Post-plant
- EN: "where should I stand after bomb plant" (real theme) · "do i hide or fight in post plant" · "when do i peek the defuser" · "where do i plant" · "how long do i wait before peeking the defuse"
- PL: "gdzie stać po podłożeniu bomby" · "chować się czy walczyć po plancie" · "kiedy wyjść na rozbrajającego" · "gdzie podkładać"

12. Clutches
- EN: "how do i play a 1v2" · "should i save or go for it 1v3" · "how do i fake defuse" · "do i have time to defuse" · "what do i do last alive with the bomb"
- PL: "jak grać 1v2" · "sejwować czy grać 1v3" · "jak zrobić fake defuse" · "czy zdążę rozbroić" · "jak grać clutcha"

13. Roles
- EN: "what role should i play" · "how do i lurk properly" · "am i a baiter if i lurk" · "how to awp on ct" · "what does support do" · "what's an anchor"
- PL: "jaką rolę grać" · "jak lurkować" · "jak grać z AWP na CT" · "co robi support" · "kto to anchor"

14. Anti-eco, eco, pistol rounds
- EN: "how do we stop losing anti ecos" · "what do i buy on pistol" · "what to buy against eco" · "how do we win an eco round"
- PL: "jak nie przegrywać antyeko" · "co kupić na pistoletówce" · "co kupić przeciwko eko" · "jak wygrać rundę eko"

15. Rules and numbers
- EN: "how long is the bomb timer" · "how long is a smoke" · "how much money for a plant" · "can ak one tap with helmet" · "how many nades can i carry" · "what's the loss bonus"
- PL: "ile trwa smoke" · "ile sekund ma bomba" · "ile kasy za podłożenie" · "czy AK zabija na hełm" · "ile granatów można mieć"

### Gaps
- No direct read of Reddit (r/LearnCSGO, r/cs2, r/GlobalOffensive), FACEIT forums or Discord FAQ write-ups was possible, so there are no counts and few verbatim titles. A proper frequency estimate needs a manual sample of roughly 200 recent r/LearnCSGO titles.
- No Polish coaching forum or Polish Discord FAQ was found; the Polish sample is four Steam search pages.
- Whether players phrase questions differently inside a review tool than on forums is unknown; the app's own query logs would be the best source once it has users.

## 2. Fundamentals content: the topic list for the knowledge base

### Takeaway
Current sources agree on a small core: crosshair placement and stop-then-shoot first, one-peek discipline, staying tradeable, waiting for utility, a handful of utility throws per map, and decisions (position, timing, buying) over raw aim below the top levels. Many of the best concept guides are CS:GO-era Dignitas articles; their principles still match 2025–2026 CS2 guides, but every number must come from section 4 or 5, not from them.

### Cited Findings
A. Mechanics
- Crosshair placement / pre-aim: keep the crosshair at head height where an enemy will appear so duels need a small adjustment, not a flick; test it by reviewing where the crosshair was when you died — [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)
- Initial crosshair placement is one of three stats that most separate FACEIT level 10 from levels 5–8 in one product's data (6.72 vs 7.46, lower is better) — [Refrag, 3 Jul 2026](https://refrag.gg/blog/three-stats-that-separate-level-10-faceit-cs2/)
- Counter-strafing: release the strafe key and tap the opposite one to stop, then shoot; accuracy is best at zero speed, crouch-walking being a partial exception; stopping too late or strafing too far both lose the duel — [Refrag, 20 Feb 2024](https://refrag.gg/blog/counter-strafing-the-key-to-precision-aim-in-counter-strike-2/)
- Avoid diagonal movement when expecting contact because stopping then needs two keys; practise in a private server or deathmatch — [ProSettings, updated 17 Dec 2025](https://prosettings.net/blog/cs2-guide-for-beginners/)
- Spray, burst, tap: each gun has a fixed learnable recoil pattern; tap or burst at mid and long range and spray up close; drill the first ten bullets of the AK and M4 — [MetaBot, Nov 2026](https://metabot.gg/en/cs2/guides/cs2-common-mistakes-how-to-rank-up)
- Wait for the crosshair to reach the head, stop, then click; panic shooting is named as a main cause of deaths at 10k–15k — [Dignitas, 12 Mar 2026](https://dignitas.gg/articles/cs2-how-to-actually-climb-the-competitive-ladders)
- Peek types: default strafe, wide swing (throws off the holder's crosshair, high risk), jiggle (information or bait), jump peek (information, bait an AWP), crouch peek (first-shot accuracy but easier target); jiggle or jump against an AWP, consider wide on long angles; expose yourself to one angle at a time ("slicing the pie"); stop shift-walking into peeks — [Dignitas, 16 Jun 2026](https://dignitas.gg/articles/cs2-how-to-improve-your-peeks)
- Shoulder peek: show only the shoulder to bait a shot and learn the enemy's position and weapon — [Dignitas afterplant guide, 2016, CS:GO-era](https://dignitas.gg/articles/blogs/CSGO/9242/when-the-bomb-is-down-an-in-depth-guide-on-how-to-play-afterplant)
- One-peek discipline: peek an angle once, take the information or the kill, then move; a re-peek needs a reason (a flash, a new position, a trade) — [BoostRoom, Jun 2026](https://boostroom.com/blog/how-to-stop-dying-first-in-cs2-positioning-timing-guide)
- Peeker's advantage: latency lets the peeker see first and the peeker is mentally ready while the holder reacts; so do not hold predictable spots — [Dignitas, Jun 2026](https://dignitas.gg/articles/cs2-how-to-improve-your-peeks)
- Positioning: have a reason to stand there, a teammate who can help and a fallback; avoid spots exposed to several angles and spots enemies pre-aim; vary position, timing and depth — [BoostRoom, Jun 2026](https://boostroom.com/blog/how-to-stop-dying-first-in-cs2-positioning-timing-guide)
- Do not commit fully to a peek, keep a path back to cover, and ask whether a spot with more cover gives the same angle; being hit slows you — [ProSettings, Dec 2025](https://prosettings.net/blog/cs2-guide-for-beginners/)

B. Team play
- Entry fragging: the job is to create space and a foothold, not to top the scoreboard; the four classic mistakes are contact before utility or teammates arrive, overextending after the first kill, dry-peeking without utility (deliberate contact plays excepted), and not pre-aiming common angles — [Refrag, 18 Oct 2025](https://refrag.gg/blog/4-of-the-worst-cs2-entry-fragging-mistakes-that-you-probably-make/)
- On an execute the entry swings wide and absorbs pressure, the second and third players look for the trade, one or two players support with flashes, smokes and molotovs, and someone watches for counter-pushes and lurks — [Hotspawn, 31 Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-play-t-side-in-cs2)
- Trading: the player right behind the entry kills the enemy who killed the entry while that enemy is still spraying or retreating; late trades get punished; flashing a teammate in is not baiting, hanging back until the enemy stops expecting you is — [Dignitas, 3 May 2018, CS:GO-era](https://dignitas.gg/articles/how-to-trade-kills-properly)
- T-side one-for-one trades are almost always good because they give map control; CT-side trades are situational — [Dignitas, 2018](https://dignitas.gg/articles/how-to-trade-kills-properly)
- A one-for-one usually favours the T side because CTs must stay spread out — [ProSettings, Dec 2025](https://prosettings.net/blog/cs2-guide-for-beginners/)
- Trade-kill success is the stat with the widest gap between FACEIT level 10 and levels 5–8 (2.43 vs 2.03 per match) and is hard to train alone because it is positional — [Refrag, 3 Jul 2026](https://refrag.gg/blog/three-stats-that-separate-level-10-faceit-cs2/)
- A first death is fine when it is tradeable or buys space or information; the useless one is isolated and untradeable — [BoostRoom, Jun 2026](https://boostroom.com/blog/how-to-stop-dying-first-in-cs2-positioning-timing-guide)
- Anchoring: the anchor holds the site alone, plays deep, uses defensive utility and cover, and aims to stay alive and delay until help arrives rather than win every duel — [Refrag roles, 21 May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- Rotations: pick the rotator by who can cover the route, keep the best solo holder on the site, announce every rotation so nobody is flanked — [Dignitas, 1 Jan 2018, CS:GO-era](https://dignitas.gg/articles/how-to-improve-your-ct-side)
- Rotate on confirmed information (several enemies seen, the bomb, heavy utility with contact), not on sound alone — [BoostRoom, Jun 2026](https://boostroom.com/blog/how-to-stop-dying-first-in-cs2-positioning-timing-guide)
- Stack and gamble stack: putting most or all players on one site, usually on eco rounds or when outnumbered — [BLAST.tv, 9 May 2024](https://blast.tv/article/key-terms-for-cs2-communication)
- Crossfires: on anti-eco rounds CTs should hold crossfires so that whoever is shot is covered — [Dignitas, 1 Mar 2018, CS:GO-era](https://dignitas.gg/articles/blogs/CSGO/12129/a-guide-to-winning-anti-ecos)
- Retakes: do not take first contact alone; wait for teammates on the other path; call your utility ("I'm smoked off") and announce planned grenades so two do not land on one spot; tap the bomb early to create doubt and draw out utility — [Refrag, 4 Nov 2025](https://refrag.gg/blog/reclaim-control-5-tips-to-improve-your-retakes-in-cs2)
- Save or retake: under MR12 keep full-buy weapons alive when the retake has no opening such as an early kill; some sites are much harder to retake than others — [Refrag, 4 Nov 2025](https://refrag.gg/blog/reclaim-control-5-tips-to-improve-your-retakes-in-cs2)
- Retake routine: gather information first, clear angles one at a time, avoid being double-peeked, have one player defuse while another fights; in a 1v1 fake the defuse behind a smoke rather than sticking it — [Dignitas, 29 Apr 2016, CS:GO-era](https://dignitas.gg/articles/blogs/CSGO/9242/when-the-bomb-is-down-an-in-depth-guide-on-how-to-play-afterplant)
- Older data suggested retake success depends on positioning, utility and clutch skill, and that the save-or-retake call depends on economy, player counts and the site — [Leetify blog, CS:GO-era](https://leetify.com/blog/which-bombsite-is-the-easiest-to-retake/)
- Post-plant: keep some utility from the execute, set crossfires, be patient and let the clock run; trade at once if a CT gets a kill; keep smokes and a molotov to deny the defuse — [Hotspawn, Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-play-t-side-in-cs2)
- Post-plant 1v1 against a defuser: assume a kit, let the defuse run briefly before peeking, shoulder-peek to bait if you are weak — [Dignitas, 2016, CS:GO-era](https://dignitas.gg/articles/blogs/CSGO/9242/when-the-bomb-is-down-an-in-depth-guide-on-how-to-play-afterplant)
- Clutches: first assess numbers, time, information and utility and ask whether saving is better; turn the round into separate 1v1s; use the time; stay silent after a fake defuse; do not reveal your position; a smoke on the bomb and a defuse from an off-angle works more often than expected; kit check by wire colour — [ProSettings, updated 8 Oct 2025](https://prosettings.net/blog/cs2-clutch-tips/)
- Teammates should stay quiet during a clutch and give only necessary information — [ProSettings comms guide, updated 17 Dec 2025](https://prosettings.net/blog/communication-in-cs2-guide/)
- Clutch odds quoted from a 2021 analysis of more than 200,000 professional matches (CS:GO-era): 1v2 about 19%, 1v3 about 4%, 1v4 about 0.6%, 1v5 under 0.1% — [Profilerr (Polish), 15 Jul 2026](https://profilerr.net/pl/najlepsze-clutche-csgo-cs2/)
- Defaults and map control: a default spreads the Ts to cover CT pushes, gather information and take contested areas one at a time with utility before executing — [Dignitas, 8 May 2016, CS:GO-era](https://dignitas.gg/articles/blogs/CSGO/9409/setting-up-a-terrorist-default)
- T-round agenda: map control, information, forcing rotations, execute, post-plant; default when you want to read the defence or the CTs are aggressive, hit fast to break a setup or on a low buy; forcing one tempo every round is the biggest mistake — [Hotspawn, Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-play-t-side-in-cs2)
- Execute, contact play, rush: an execute is an organised hit with smokes, flashes and molotovs; a contact play creeps silently and bursts when seen; a rush runs in at round start — [BLAST.tv, May 2024](https://blast.tv/article/key-terms-for-cs2-communication)
- Fakes need map control and information, otherwise good teams ignore the noise — [Hotspawn, Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-play-t-side-in-cs2)
- Lurking: a solo late-round player away from the main hit who cuts rotations and closes post-plants; too passive and it becomes baiting — [Refrag roles, May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- AWP: plan the fallback before the shot, hold the crosshair still instead of flicking, aim centre mass, do not re-peek (peek from a new spot or behind a flash), save the AWP when the round is lost, vary early positions — [Refrag, 27 Feb 2024](https://refrag.gg/blog/cs2-awp-tips/)
- Anti-eco: stay tradeable, fight at range where rifles beat pistols, move as a unit, still buy utility, do not send a lone lurker with a rifle, hold for the rush; a common mix is two or three SMGs taking contact with rifles trading behind — [Dignitas, 1 Mar 2018, CS:GO-era](https://dignitas.gg/articles/blogs/CSGO/12129/a-guide-to-winning-anti-ecos)
- Saving and exit frags: saving carries gear into the next round; exit kills on saving players damage the enemy economy — [BLAST.tv, May 2024](https://blast.tv/article/key-terms-for-cs2-communication)
- Do not die for nothing or with the bomb in an unrecoverable spot; ignore personal stats — [ProSettings, Dec 2025](https://prosettings.net/blog/cs2-guide-for-beginners/)
- Communication: use named callouts, give exact numbers, name the AWP, call enemy and own utility, call when you leave a position, call deaths before venting, lead with location, mark guesses as guesses and old information with its age, announce any change of plan — [ProSettings, Dec 2025](https://prosettings.net/blog/communication-in-cs2-guide/)
- Solo queue: you control your aim, a few high-impact grenades per map and your own review; do not rely on random teammates for utility — [Refrag, 25 Feb 2025](https://refrag.gg/blog/3-ways-to-make-your-cs2-soloq-experience-less-painful)
- Solo-queue calls should be short ("flash me", "trade me", "wait"); stay nearer to teammates and avoid complicated solo plays — [BoostRoom, Jun 2026](https://boostroom.com/blog/how-to-stop-dying-first-in-cs2-positioning-timing-guide)

C. Utility theory
- Priorities: smokes first (block sightlines, enable executes, cover defuses, put out fire), flashes as the entry and duel tool (warn teammates), molotov or incendiary for area denial, clearing corners and stalling a defuse, HE lowest priority unless stacked, decoy as cheap fake presence — [csdb.gg grenade guide, reviewed 13 Jul 2026](https://csdb.gg/guides/grenade-guide/)
- One-way smokes sit on a ledge or elevation so the holder sees feet while hidden; reposition once the enemy adapts — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/)
- Retake utility: keep smokes and flashes, smoke the bomb for the defuse, flash from several angles at once, burn post-plant spots — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/)
- Pop flash: thrown so the enemy gets no warning and cannot turn away; anti-flash means turning to a wall or floor with a teammate covering — [BLAST.tv, May 2024](https://blast.tv/article/key-terms-for-cs2-communication)
- Use utility early in a round rather than dying with it, but time it: a flash thrown far too early helps little — [ProSettings, Dec 2025](https://prosettings.net/blog/cs2-guide-for-beginners/)
- Learn about five throws per map on the two or three maps you play before adding more — [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)
- A teammate can open an enemy smoke with an HE so the AWPer gets one shot and falls back — [Refrag, Feb 2024](https://refrag.gg/blog/cs2-awp-tips/)
- A flash can hide the defuse sound (ninja defuse) — [Dignitas, 2016, CS:GO-era](https://dignitas.gg/articles/blogs/CSGO/9242/when-the-bomb-is-down-an-in-depth-guide-on-how-to-play-afterplant)

D. Practice and mindset
- Warm-up of 10–15 minutes before the first match: one-taps, about 30 seconds of AK and M4 spray, a few minutes of counter-strafe shooting; a mediocre daily warm-up beats a perfect occasional one — [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)
- An under-one-hour routine: 10 min aim warm-up, 10 min recoil and prefire on the map, 5 min utility, one or two games with a single focus, 5 min reviewing one death — [MetaBot, Nov 2026](https://metabot.gg/en/cs2/guides/cs2-common-mistakes-how-to-rank-up)
- The three aim components that matter are crosshair placement, counter-strafing and flicking; tracking matters little; deathmatch gives volume but less realistic duels — [Refrag, 21 Dec 2024](https://refrag.gg/blog/cs2-aim-training-guide/)
- Demo review once or twice a week, watching only your own deaths and asking whether you needed to be there and needed that fight — [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)
- Two focused matches beat five tilted ones; judge a session by whether you followed the plan, not by rating change; stop when tilted — [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)

### Inferences
- Proposed topic list for cards (one idea per card): crosshair placement; stop-then-shoot and counter-strafe; tap/burst/spray by range; peek types and when to use each; one-peek rule; isolating angles; holding versus peeking and peeker's advantage; fallback and cover; entry job; entry mistakes; second player and trade timing; spacing; baiting versus supporting; anchoring and delaying; rotating on confirmed information; stacks; crossfires; retake sequence; save-or-retake; tapping the bomb; post-plant patience and crossfires; 1v1 versus a defuser; clutch checklist; man-advantage discipline; default and map control; execute roles; pace changes; fakes; lurking; AWP habits; anti-eco discipline; eco-round play; saving and exit frags; comms checklist; solo-queue adjustments; utility priorities; smoke uses; flash types and anti-flash; molotov uses; HE stacking; decoy uses; retake and post-plant utility; how many lineups to learn; warm-up; weekly demo review; tilt rules; plus the economy and constants cards from sections 4 and 5.
- The "why did I die" answers can be drawn from a closed list that two independent sources share (Refrag Coach categories and the BoostRoom list): alone or untradeable, before utility landed, moving while shooting, re-peek, crosshair off the angle, overextended after a kill, exposed spot with no fallback, rotated on a guess. These map well onto detector findings.
- CS:GO-era Dignitas guides are safe for principles (trading, defaults, afterplant, anti-eco, rotations) but not for prices, timers or weapon balance.

### Gaps
- No dedicated, recent source was read for off-angles, crossfire construction, spray-pattern specifics, or IGL calling in matchmaking; cards on these would rest on general statements only.
- No source gave a numeric trading distance or timing; the guides stay qualitative.
- The first-death and solo-queue material comes partly from a boosting company's blog (BoostRoom); the advice is conventional but the source is commercial.
- No book-length treatment was found.

## 3. Roles

### Takeaway
Modern sources describe five to seven roles (IGL, AWPer, entry, support, lurker, anchor, plus star rifler and rotator), stress that roles are conventions rather than game rules, and note that players combine them. Role cards should describe duties and common failure modes, and say that in matchmaking a role is a per-round job rather than a fixed identity.

### Cited Findings
- IGL: calls strategy and reads the mid-round, prepares strats and anti-strats, and often has weaker statistics because of the workload — [Refrag, 21 May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- AWPer: either a defensive AWPer who holds key areas and punishes mistakes or an aggressive one who opens rounds; teams are often built around the AWPer's comfort — [Refrag, May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- Star rifler: the top fragger who gets the most important positions on both sides — [Refrag, May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- Entry fragger: takes space on the site and challenges the anchor; success includes being traded — [Refrag, May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- Support: throws most set utility, flashes for teammates and trades as the second player in the fight — [Refrag, May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- Anchor: CT who defends a site, survives as long as possible and makes attackers hunt him — [Refrag, May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- Lurker: plays alone away from the hit, cuts rotations, closes post-plants; needs patience and timing; risks being seen as a baiter — [Refrag, May 2025](https://refrag.gg/blog/cs2-team-roles-explained/)
- An earlier overview lists five roles (entry, AWPer, support, IGL, lurker), calls support underrated, and says the lurker's information feeds the IGL's mid-round calls — [BLAST.tv, 8 Sep 2023](https://blast.tv/article/roles-and-positions-in-cs2)
- Rotator: an active CT who contests early and moves first when information allows; anchor is the last to leave the site — [BLAST.tv, 9 May 2024](https://blast.tv/article/key-terms-for-cs2-communication)
- Entries may have modest statistics and utility players little scoreboard credit while both add a lot — [ProSettings, Dec 2025](https://prosettings.net/blog/cs2-guide-for-beginners/)
- At 10k–15k a coach-style guide advises picking one or two roles per map, copying a professional in that role and building a utility plan for the position — [Dignitas, 12 Mar 2026](https://dignitas.gg/articles/cs2-how-to-actually-climb-the-competitive-ladders)
- Role guides surfaced by search add that roles are not built into the game, that a "second entry" follows the entry to make the trade, and that the IGL usually doubles as support or rifler (search snippets, pages not opened) — [esports.gg roles guide](https://esports.gg/guides/counter-strike-2/all-roles-in-cs2)

### Inferences
- "Second entry / trader" and "support" overlap in current sources: the trader is described inside the support role (Refrag) or inside the execute description (Hotspawn), not as a separate role.
- For a personal coach reviewing one player, role should be inferred per round from behaviour (first contact, utility thrown, distance from team) rather than asked for.

### Gaps
- No source describing how roles are assigned or rotated in solo matchmaking was read.
- The esports.gg, bo3.gg and csdb.gg role pages were seen only as search snippets.

## 4. Economy under MR12

### Takeaway
The competitive money values are in the game's own config and weapon file and were read directly; the changes since launch are the $600 plant-then-defused award and cheaper M4A4 and incendiary (May 2024), kill-reward changes for Zeus, CZ75 and XM1014 (April 2024), M4A4 $2,900 and FAMAS $1,950 (January 2025), the CT $50 team award per T killed (July 2025), and MP7, MP5-SD and PP-Bizon $100 cheaper (January 2026). Several 2025–2026 guides still print the old $800 plant award. Guides disagree on whether a win resets the loss bonus or lowers it by one step; the game's own console-variable default says it steps down by one, and the loss counter starts each half at 1, so a lost pistol round pays $1,900.

### Cited Findings
Core money values (competitive; applies to the game files as mirrored on 30 Nov 2026, after the 23 Nov 2026 update)

| Item | Value | Source | Notes / last change |
|---|---|---|---|
| Start money | $800 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `mp_startmoney 800` |
| Money cap | $16,000 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `mp_maxmoney 16000` |
| Regulation length | 24 rounds, 12 per half | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg); [Valve feed, 31 Aug 2023](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1698883200) | `mp_maxrounds 24`; Valve moved Competitive to 12-round halves on 31 Aug 2023 |
| Overtime length | 6 rounds | **[raw]** [Valve feed, 31 Aug 2023](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1698883200) | Valve's post describes a 6-round overtime on a tie |
| Round win, elimination | $3,250 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_team_elimination_bomb_map` |
| Round win, time runs out (CT) | $3,250 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_team_win_by_time_running_out_bomb` |
| Round win, bomb explodes (T) | $3,500 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_team_terrorist_win_bomb` |
| Round win, defuse (CT) | $3,500 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_team_win_by_defusing_bomb` |
| Loss bonus base and step | $1,400 + $500 per step | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_team_loser_bonus 1400`, `cash_team_loser_bonus_consecutive_rounds 500` |
| Loss bonus ladder | $1,400 / $1,900 / $2,400 / $2,900 / $3,400 (cap) | [Hotspawn, 30 Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2) | Scoreboard meter 0–4; 0 = $1,400, 4 = $3,400 |
| Loss counter at start of a half | 1 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `mp_starting_losses 1` |
| Effect of a round win on the loss counter | steps down by one level (does not reset) | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `mp_consecutive_loss_aversion 1`; the cvar's own description: 0 = a win fully resets, 1 = first win steps down, 2 = first win holds then steps down. Not overridden in the competitive cfg |
| Loss counter maximum | 4 (= $3,400) | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `mp_consecutive_loss_max 4` |
| Overtime engine defaults | 6 rounds, $10,000 start money per overtime half | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `mp_overtime_maxrounds 6`, `mp_overtime_startmoney 10000`; whether Premier servers override the money was not confirmed |
| Shorthanded bonus eligibility | after 2 previous rounds shorthanded; kicked players ignored | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `mp_shorthanded_cash_bonus_round_delay 2` |
| T team award, bomb planted but defused | $600 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg); [Valve feed, 23 May 2024](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000) | Reduced from $800 on 23 May 2024 |
| Planter bonus | $300 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_player_bomb_planted` |
| Defuser bonus | $300 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_player_bomb_defused` |
| CT team award per T eliminated | $50 to each CT | **[raw]** [Valve feed, 16 Jul 2025](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1759276800) | Added with Premier Season Three; paid win or lose; cvar `cash_team_per_dead_enemy 50` in the [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) |
| Default kill reward | $300 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_player_killed_enemy_default`, factor 1 |
| Team kill | −$300 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_player_killed_teammate` |
| Shorthanded bonus cvar | $1,000 | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `cash_team_bonus_shorthanded`; conditions not confirmed |
| Sell-back in buy menu | enabled | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `sv_sellback_enabled 1` |

Kill rewards by weapon (competitive) — **[raw]** [weapons.vdata `m_nKillAward`](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata)

| Weapon group | Reward |
|---|---|
| Knife | $1,500 |
| Nova, MAG-7, Sawed-Off | $900 |
| XM1014 | $600 (was $900 before 25 Apr 2024) |
| MAC-10, MP9, MP7, MP5-SD, UMP-45, PP-Bizon | $600 |
| P90 | $300 |
| All pistols including CZ75-Auto | $300 (CZ75 was $100 before 25 Apr 2024) |
| Rifles, SSG 08, auto-snipers, M249, Negev | $300 |
| Grenades | $300 |
| AWP | $100 |
| Zeus x27 | $100 (was $0 before 25 Apr 2024) |

- The April 2024 note gives Casual-mode rewards at half the competitive values for the three changed weapons — [Valve feed, 25 Apr 2024](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000)

Prices — **[raw]** [weapons.vdata `m_nPrice`](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata)

| Category | Prices |
|---|---|
| Pistols | Glock-18 $200, USP-S $200, P2000 $200, P250 $300, Dual Berettas $300, Five-SeveN $500, Tec-9 $500, CZ75-Auto $500, R8 Revolver $600, Desert Eagle $700 |
| SMGs | MAC-10 $1,050, UMP-45 $1,200, MP9 $1,250, PP-Bizon $1,300, MP7 $1,400, MP5-SD $1,400, P90 $2,350 |
| Shotguns and LMGs | Nova $1,050, Sawed-Off $1,100, MAG-7 $1,300, XM1014 $2,000, Negev $1,700, M249 $5,200 |
| Rifles | Galil AR $1,800, FAMAS $1,950, AK-47 $2,700, M4A4 $2,900, M4A1-S $2,900, SG 553 $3,000, AUG $3,300 |
| Snipers | SSG 08 $1,700, AWP $4,750, G3SG1 $5,000, SCAR-20 $5,000 |
| Gear | Kevlar $650, Kevlar + helmet $1,000, defuse kit $400, Zeus x27 $200 |
| Grenades | Decoy $50, flashbang $200, smoke $300, HE $300, molotov $400, incendiary $500 |

Changes 2024–2026 (Valve release notes)
- 25 Apr 2024: Zeus kill reward $0 to $100, CZ75-Auto $100 to $300, XM1014 $900 to $600; the buy menu now shows the minimum money a player is guaranteed next round — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000)
- 23 May 2024: plant-but-defused T award $800 to $600, M4A4 $3,100 to $3,000, incendiary $600 to $500 with reduced spread and duration — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000)
- 28 Jan 2025 (Premier Season Two): M4A4 to $2,900; FAMAS more accurate and $1,950; crouching accuracy reduced for MP9, MP5-SD and MP7 — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)
- 16 Jul 2025 (Season Three): CT team award of $50 per T eliminated; incendiary fire spreads faster; MP9 recoil up and jumping accuracy sharply down — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1759276800)
- 21 Jan 2026 (Season Four): MP7 and MP5-SD $100 cheaper with slightly more damage and less fall-off; PP-Bizon $100 cheaper — [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1769040000)
- 18 Mar 2026: reloading a magazine-fed weapon now discards what is left in the magazine and takes a full one from reserve ("ammo economy" rather than money, but it changes buying and saving habits) — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1773878400)
- 22 Sep 2026: the four-grenade limit now also caps how many grenades a player may buy in a round — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1790121600)

Buying logic according to guides
- Loss bonus after a win: one 2026 guide says a win lowers the meter by one $500 step and that the meter starts each game at 1, which matches the game's own cvar description in the table above — [Hotspawn, 30 Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2); contradicted by a 2025 guide that says a win resets the next loss to $1,400 — [Dignitas, 18 Sep 2025](https://dignitas.gg/articles/cs2-economy-tips-managing-money-for-competitive-wins)
- Full-buy targets: about $5,000 as T and $6,000 as CT including utility — [ProSettings, updated 17 Dec 2025](https://prosettings.net/blog/cs2-economy-guide/); roughly $4,700 as T and a $5,300 minimum as CT — [Hotspawn, Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2)
- Eco: buy nothing or a cheap pistol to guarantee a full buy next round; half buy: spend but keep enough for the next full buy; force buy: spend everything because this round must be won; hero buy: one player on a rifle while the rest save, agreed first — [ProSettings, Dec 2025](https://prosettings.net/blog/cs2-economy-guide/)
- Three situations for a force: last round of the half, the enemy buy is weak, or the loss bonus is too low for saving to produce a real buy — [Hotspawn, Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2)
- A $2,000 guideline: on a three-loss streak keep at least $2,000 after buying so that the next round is a full buy — [CSSkill lab, undated 2026](https://www.csskill.com/lab/economy-and-utility-masterclass/cs2-economy-explained/the-mr12-loss-bonus-system)
- Double eco, bonus round (keep the SMGs after winning round two), saving the AWP by picking it up, economic reset — [Dignitas, 18 Sep 2025](https://dignitas.gg/articles/cs2-economy-tips-managing-money-for-competitive-wins)
- Double eco as a term: money and loss bonus are both too low, so forcing is better than saving twice — [BLAST.tv, May 2024](https://blast.tv/article/key-terms-for-cs2-communication)
- Reading the enemy: watch their last buy, survivors, plants and loss meter; if Ts planted in round one expect a force in round two — [Hotspawn, Jan 2026](https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2)
- Drops and matching: treat money as shared, buy with the team, drop when you have spare, never full-buy alone on a team eco; purchases can be refunded in the buy menu until the item is dropped or used — [ProSettings beginners guide, Dec 2025](https://prosettings.net/blog/cs2-guide-for-beginners/)
- Anti-eco buying: SMGs and shotguns pay more per kill but are a risk if the enemy forces — [ProSettings, Dec 2025](https://prosettings.net/blog/cs2-economy-guide/)
- Simple rules for new players: armour on pistol rounds; MP7 or Five-SeveN (CT) and MAC-10 or Galil (T) on half or force buys; M4 or AK on full buys — [Dignitas, 12 Mar 2026](https://dignitas.gg/articles/cs2-how-to-actually-climb-the-competitive-ladders)
- Pistol round: armour is the most reliable purchase; on CT at least one player takes a smoke and a kit — [Skin.Club (Polish edition), Jan 2026](https://community.skin.club/pl/artykuly/pistol-round-in-cs2)
- Under MR12 keep full-buy weapons alive when a retake has no opening — [Refrag, 4 Nov 2025](https://refrag.gg/blog/reclaim-control-5-tips-to-improve-your-retakes-in-cs2)

### Inferences
- With `mp_starting_losses 1` and a $500 step, the config implies a team that loses the pistol round receives $1,900, not $1,400; the ladder a team actually sees in a half therefore starts at $1,900. This supports Hotspawn's "meter starts at 1" reading over the guides that list $1,400 as the first loss.
- With `mp_consecutive_loss_aversion 1`, a team on the maximum loss bonus that wins one round and then loses again should receive $2,900 (one step below the cap), not $1,400. Guides that describe a full reset (Dignitas Sep 2025, and the "resets to $1,400" warning seen in search snippets) describe mode 0, which is not the shipped default. One in-game check of the scoreboard loss meter would settle this beyond doubt.
- Full utility costs $1,100 on T (smoke + two flashes + molotov) and $1,200 on CT (incendiary instead), from the price table; a full T buy of AK-47 + Kevlar and helmet + full utility is 2,700 + 1,000 + 1,100 = $4,800, and a full CT buy of M4 + Kevlar and helmet + full utility + kit is 2,900 + 1,000 + 1,200 + 400 = $5,500. The guides' round figures ($4,700–5,000 T, $5,300–6,000 CT) bracket these sums.
- Guides that still state an $800 award for planting and losing (ProSettings Dec 2025, Hotspawn Jan 2026, Dignitas Sep 2025) are out of date on that number; the game file and Valve's note both say $600. Cards must not copy that figure from guides.
- The CT $50 award means a CT team that kills all five Ts gains $250 each on top of the round outcome, which slightly softens CT losing streaks.

### Gaps
- Loss counter after a win: resolved from the cvar default and its description (steps down by one), but official matchmaking servers could in principle override a default server-side; I found no Valve prose statement for CS2, and guides conflict.
- Overtime start money: the engine default is $10,000 and overtime is off by default (`mp_overtime_enable false`); the values official Premier and Competitive servers actually run were not confirmed.
- The rule about surviving Terrorists receiving no loss money when time runs out without a plant is hinted at by one guide but was not confirmed.
- Exactly when the $1,000 shorthanded bonus is paid was not confirmed.
- Casual-mode values other than the three in the April 2024 note were not checked.

## 5. Game constants

### Takeaway
Timers, limits, prices, speeds, damage inputs, the C4 timer and fire lifetimes are confirmed from game files and Valve notes; smoke duration, flash duration, defuse times and plant time exist only in guide sites (smoke figures conflict: 15, 18 or about 20 seconds), so cards should give those as approximate or the project should measure them from its own demos. CS2 changed several long-standing habits in 2024–2026: multi-action binds are ignored, reloads throw away the magazine, a silent slow reload exists, un-scoping is silent, C4 damage was rebuilt, and firing is delayed 150 ms after leaving a defuse.

### Cited Findings
Timers, limits and rules

| Constant | Value | Source | Version / date |
|---|---|---|---|
| Round time | 1.92 min (1:55) | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `mp_roundtime_defuse 1.92`, read 30 Nov 2026 |
| Freeze time | 15 s | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `mp_freezetime 15` |
| Buy time | 20 s | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `mp_buytime 20` |
| C4 timer | 40 s | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `mp_c4timer 40` (engine default, not overridden in the competitive cfg); also in [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-defuse-cs2/) |
| C4 plant time | about 3.2 s (same article also says about 3.5 s) | [GameRiv, 23 Oct 2023](https://gameriv.com/how-long-does-it-take-to-plant-and-defuse-c4-in-counter-strike-2/) | Low reliability; not in game files I read |
| Molotov fire lifetime | 7 s average per flame | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `inferno_flame_lifetime 7` |
| Incendiary fire lifetime | 5.5 s average per flame | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `inferno_flame_lifetime_incendiary 5.5` |
| Fire damage | 40 per second (both sides), applied every 0.2 s | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `inferno_damage 40`, `inferno_damage_ct 40`, `inferno_damage_timer 0.2` |
| Fire spread limit | 150 units molotov, 110 units incendiary, up to 16 flames | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `inferno_max_range 150`, `inferno_max_range_ct 110`, `inferno_max_flames 16` |
| Half-time length | 15 s target | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `mp_halftime_duration 15` |
| Ladder top speed | 78% of running speed | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `sv_ladder_scale_speed 0.78` |
| Bunnyhop speed limit | jump speed may not exceed 1.1× max speed | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | description of `sv_enablebunnyhopping false`; a guide puts the practical cap near 300 u/s — [csdb.gg movement guide, reviewed 2 Mar 2026](https://csdb.gg/guides/movement-guide/) |
| Hit slowdown (tagging) delay | 2 ticks | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `sv_predictable_damage_tag_ticks 2`; the size of the slowdown was not found |
| "Flashed" kill-feed threshold | 0.7 flash alpha | **[raw]** [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt) | `sv_flashed_amount_for_blind_kill 0.7` |
| Defuse time | 10 s without kit, 5 s with kit | [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-defuse-cs2/) | Kit $400 in weapons.vdata |
| Firing delay after leaving a defuse | 150 ms, weapon lowered, no scoping | **[raw]** [Valve feed, 14 Oct 2025](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1775001600) | New in Oct 2025 |
| Grenades carried | 4 total, at most 2 flashbangs | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `ammo_grenade_limit_total 4`, `ammo_grenade_limit_flashbang 2` |
| Grenades bought per round | capped by the same total | **[raw]** [Valve feed, 22 Sep 2026](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1790121600) | New in Sep 2026 |
| Other grenade types | 1 each of smoke, HE, molotov/incendiary, decoy | [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/) | Guide site |
| Friendly fire | bullets 33%, grenades 85%, own grenade 100% | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `ff_damage_reduction_*` |
| Drops on death | best gun, all grenades, defuser | **[raw]** [competitive cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg) | `mp_death_drop_*` |
| Tactical timeouts | 3 in regulation, 1 in overtime | **[raw]** [Valve feed, 6 Sep 2023](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1698883200) | Limited Test note; not re-checked |
| Map guides in Competitive | first 5 rounds of each half, 30 nodes | [Valve feed, 18 Mar 2026](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1773878400) | `sv_allow_annotations_access_level 1` in cfg |
| Zeus x27 | reusable after 30 s recharge | **[raw]** [Valve feed, 6 Feb 2024](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000) | `mp_taser_recharge_time 30` in the convars dump |
| Walking (Shift) and jumping | walking is about half of running speed; standard jump about 54 units, crouch-jump up to about 65 units | [csdb.gg movement guide, reviewed 2 Mar 2026](https://csdb.gg/guides/movement-guide/) | Guide site, approximate |

Grenades
- Smoke duration: about 20 seconds, said to be a couple of seconds longer than CS:GO's 18 — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/); other guides say 18 or 15 seconds (one counts from full bloom), the same site's item page says roughly 18, and I found no Valve figure and no smoke-duration cvar in the dump — [swap.gg](https://swap.gg/blog/how-long-does-smoke-last-in-cs2)
- Smokes and explosions: since late October 2024 an HE inside a smoke also clears the smoke screen effect for players inside it; HE grenades do not affect smokes through walls (Limited Test, Mar 2023) — **[raw]** [Valve feed, 28 Oct 2024](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)
- Smoke and fire: overlapping smokes extinguishing molotov fire too early was fixed in Aug 2025, and smokes put out fire — [Valve feed, 26 Aug 2025](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1759276800)
- Bomb explosions interact with smoke clouds and fire since 20 Jul 2026 — [Valve feed, Jul 2026](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1784592000)
- Molotov burns about 7 seconds, incendiary about 5.5 seconds, about 40 HP per second in the fire (these guide figures agree with the cvar defaults in the table above) — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/)
- Incendiary: price cut to $500 with reduced spread and duration (23 May 2024); fire spreads faster (16 Jul 2025) — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1759276800)
- A molotov or incendiary that bounces off an enemy gets a one-time fuse extension so it does not burst in the air (27 Jan 2026) — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1775001600)
- Flashbang: full blindness up to about 5 seconds depending on exposure; turning at least 90 degrees away reduces it — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/); another guide says up to 3 seconds for a direct flash (search snippet) — [cs2pulse](https://cs2pulse.com/flash-bangs)
- One coaching product counts a flash as effective when it blinds an enemy for at least 1.5 seconds — [Refrag Coach](https://refrag.gg/coach/)
- HE: base damage 99 and range 350 units in the game file — **[raw]** [weapons.vdata](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata); about 98 HP unarmoured and 57 HP armoured at point blank — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/)
- HE grenades exploding in mid-air near the ground are no longer treated as ground explosions (30 Jan 2026) — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1775001600)
- Decoy lasts about 15 seconds and does about 5 HP when it pops — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/)
- Throw types: left click long, right click short underhand, both medium — [csdb.gg, Jul 2026](https://csdb.gg/guides/grenade-guide/); a 50% throw is guaranteed when both buttons are held long enough — [Valve feed, 16 Feb 2024](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000)

Bomb
- C4 damage was rebuilt in July 2026: precomputed per map, the blast wave spreads from the bomb, weakens around corners and does not pass through walls, the map-wide minimum damage was removed, and the health bar previews expected damage once the bomb is audible — [Valve feed, 7–20 Jul 2026](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1784592000)
- Kit check: wires blue and green mean a kit, blue and yellow mean none — [ProSettings, Oct 2025](https://prosettings.net/blog/cs2-clutch-tips/)
- Near the bomb, defusing takes priority over picking up a weapon (Oct 2024) — [Valve feed, 28 Oct 2024](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)

Movement, weapons and damage inputs — **[raw]** [weapons.vdata](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata) (max running speed in units per second, second value scoped or alternate; base damage; armour ratio)

| Weapon | Max speed | Damage | Armour ratio | Magazine |
|---|---|---|---|---|
| Knife, C4 | 250 | — | — | — |
| Grenades | 245 | — | — | — |
| Glock, USP-S, P2000, P250, Five-SeveN, Tec-9, CZ75, Dual Berettas | 240 | 30 / 35 / 35 / 38 / 32 / 33 / 31 / 38 | 0.94 / 1.01 / 1.01 / 1.28 / 1.823 / 1.812 / 1.553 / 1.15 | 20 / 12 / 13 / 13 / 20 / 18 / 12 / 30 |
| Desert Eagle | 230 | 53 | 1.864 | 7 |
| MAC-10, MP9, PP-Bizon | 240 | 29 / 26 / 27 | 1.15 / 1.2 / 1.26 | 30 / 30 / 64 |
| MP5-SD | 235 | 28 | 1.25 | 30 |
| UMP-45, P90 | 230 | 35 / 26 | 1.3 / 1.38 | 25 / 50 |
| MP7 | 220 | 30 | 1.25 | 30 |
| AK-47, Galil AR | 215 | 36 / 30 | 1.55 / 1.55 | 30 / 35 |
| M4A4, M4A1-S | 225 | 33 / 38 | 1.4 / 1.4 | 30 / 20 |
| FAMAS | 220 | 30 | 1.4 | 25 |
| AUG | 220 (150 scoped) | 28 | 1.8 | 30 |
| SG 553 | 210 (150 scoped) | 30 | 2.0 | 30 |
| SSG 08 | 230 | 88 | 1.7 | 10 |
| AWP | 200 (100 scoped) | 115 | 1.95 | 5 |
| SCAR-20, G3SG1 | 215 (120 scoped) | 80 | 1.65 | 20 |
| Nova / XM1014 / MAG-7 / Sawed-Off | 220 / 215 / 225 / 210 | 26 / 20 / 30 / 32 per pellet | 1.0 / 1.6 / 1.5 / 1.5 | 8 / 7 / 5 / 7 |
| Negev / M249 | 150 / 195 | 35 / 32 | 1.42 / 1.6 | 150 / 100 |
| Zeus x27 | 230 | 500 | 2.0 | 1 |

- Headshot multiplier is 4.0 for almost every weapon, 3.475 for the M4A1-S and 3.9 for the Desert Eagle — **[raw]** [weapons.vdata](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata)
- Armour penetration shown in guides is half the armour ratio: AK-47 77.5%, M4A4 70% — [DMarket damage guide (search snippet)](https://dmarket.com/blog/cs2-damage)
- Without a counter-strafe, natural deceleration takes about 100 ms; a jiggle peek exposes you for roughly 100–200 ms; after an AWP shot there is roughly 1.5 seconds before the next — [csdb.gg, reviewed 13 Jul 2026](https://csdb.gg/guides/advanced-mechanics-guide/)

Engine behaviour and 2024–2026 mechanic changes
- Sub-tick: CS2 timestamps inputs precisely instead of rounding them to the next tick as CS:GO did — [csdb.gg, Jul 2026](https://csdb.gg/guides/advanced-mechanics-guide/)
- Peeker's advantage in the steady state was reduced by 16 ms on 6 Feb 2024 — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1719792000)
- Since 19 Aug 2024, binds with more than one movement or attack action are ignored by default, which removes null binds and jump-throw binds, and hardware-assisted counter-strafing (Snap Tap style) is detected on official servers — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)
- Jump throws are a built-in skill: a dedicated sound plays when a grenade is correctly jump-thrown (Limited Test, 30 Mar 2023), other players can hear that grunt since Aug 2024, the grenade preview camera shows the jump-throw result (13 Nov 2024), and consistency was improved again on 18 May 2026 — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1779148800)
- Jump height consistency was tightened on 28 Oct 2024 (to within 0.015625 of a unit, per the fetched summary) — [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)
- Since 21 Jan 2026 jumping and landing no longer affect stamina; the landing slowdown depends on landing time and, from 22 Jan, landing speed — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1775001600)
- Reload overhaul (18 Mar 2026): reloading discards the rest of the magazine, reserves are counted and were retuned per weapon — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1773878400)
- Silent reload (22 Sep 2026): holding the reload key reloads silently but slowly; un-scoping a sniper rifle no longer makes a sound — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1790121600)
- Optional damage prediction was added on 13 Nov 2024 and is inactive at high ping — [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)
- Tagging effects are slightly delayed since 14 Aug 2024 to reduce teleport-like corrections — [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)
- AUG reload time was cut by half a second in Oct 2026 (fetched summary) — [Valve feed, Oct 2026](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements)

Premier and map pool context
- A CS Rating needs 10 wins at the start of a season; promotion and relegation matches happen every 5,000 points (colour boundaries) — [Valve feed, 28 Jan 2025 and 10 Oct 2023](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1743465600)
- Active Duty changes: Dust II for Overpass (25 Apr 2024); Train for Vertigo (28 Jan 2025); Overpass for Anubis (16 Jul 2025); Anubis for Train (21 Jan 2026); Cache for Overpass (8 Jul 2026) — **[raw]** [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1784592000)
- Premier map selection since 22 Sep 2026: team 1 picks one map, team 2 picks two, team 1 picks a fourth, and one of the four is drawn at random — [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1790121600)
- Retakes returned as an official mode on 22 Oct 2025 — [Valve feed](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements&enddate=1775001600)

### Inferences
- One-tap arithmetic from the file values: AK-47 headshot on a helmet = 36 × 4 × 0.775 ≈ 111 (lethal at close range); M4A4 = 33 × 4 × 0.70 ≈ 92 and M4A1-S = 38 × 3.475 × 0.70 ≈ 92 (not lethal on a full-health helmeted player). The hit-group and range fall-off rules themselves were not sourced, so a card should state the outcome ("AK one-taps through a helmet at close range, the M4s do not") only after the owner confirms it in-game or against a damage table.
- From the Active Duty changes, the pool on 1 Dec 2026 should be Ancient, Anubis, Cache, Dust II, Inferno, Mirage and Nuke (derived by applying each swap in order; not read from a single statement).
- The reserve-ammo field in weapons.vdata now holds small integers (for example 3 for the AK-47, 4 for the M4A4, 2 for the AWP, 32 for pump shotguns), consistent with reserves being counted in spare magazines or shells after March 2026; I did not confirm the unit per weapon.
- Smoke, fire and decoy durations can be measured exactly from the project's own demos (detonation and expiry events), which would be a better source for cards than guide sites.

### Gaps
- Smoke duration: no authoritative figure; guide sites say 15, 18 or about 20 seconds. Smoke bloom time and the length of the HE gap (guides say 2–3 seconds) were not confirmed.
- Flash maximum duration and fuse times and decoy duration come from a single SEO-style knowledge base (csdb.gg); the Counter-Strike wiki and Liquipedia refused automated reading. Fire lifetimes are cvar averages per flame, so the visible fire can end slightly earlier or later than 7 s and 5.5 s.
- Exact walking and crouching speeds, the speed threshold for accurate shots, tagging slowdown size, range fall-off formula and hit-group multipliers were not sourced; C4 plant time rests on one 2023 article that contradicts itself (3.2 s or 3.5 s).
- Defuse times (10 s and 5 s) are from guide sites; they are not cvars in the dump.
- The 0.015625-unit jump figure, the AUG reload change and the Premier map-pick wording were read only through the summariser.

## 6. Authoritative sources for numbers

### Takeaway
Two sources are both primary and machine-readable: Valve's release notes through the Steam News API, and the shipped game data mirrored by SteamTracking/GameTracking-CS2 (competitive config, weapons.vdata and the console-variable dump with Valve's own descriptions). Guide sites are useful for durations that are not in those files but they lag behind patches; the wiki-type sites could not be fetched automatically.

### Cited Findings
- The Steam News API returns Valve's CS2 release notes with dates and full text and can be paged back by date; it covered every patch from the 2023 Limited Test to 23 Nov 2026 — [Steam News API, app 730](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=730&count=100&maxlength=0&feeds=steam_community_announcements)
- The competitive game-mode config holds all round money cvars, timers and grenade limits as plain text — [gamemode_competitive.cfg](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/cfg/gamemode_competitive.cfg)
- weapons.vdata holds price, kill award, damage, headshot multiplier, armour ratio, range, speed and magazine size for every weapon and grenade; its prices matched every price change in Valve's notes (M4A4 $2,900, FAMAS $1,950, incendiary $500, MP7 and MP5-SD $1,400, PP-Bizon $1,300) — [weapons.vdata](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/scripts/weapons.vdata)
- The same repository publishes a dump of every console variable with its default value and Valve's own description (for example the loss-bonus behaviour after a win, the C4 timer, fire lifetimes and overtime defaults); a game-mode config overrides these where it sets a value — [convars dump](https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/DumpSource2/convars.txt)
- The repository tracks only the English localisation file, so official Polish item names cannot be taken from it — [GameTracking-CS2 resource folder](https://api.github.com/repos/SteamTracking/GameTracking-CS2/contents/game/csgo/pak01_dir/resource)
- ProSettings' economy guide was last modified 17 Dec 2025 and includes the CT $50 award but still lists $800 for a plant on a lost round — [ProSettings](https://prosettings.net/blog/cs2-economy-guide/)
- Hotspawn's January 2026 economy guide omits the CT $50 award and lists the CZ75 at $100 per kill and $800 for a lost plant, all superseded by Valve notes — [Hotspawn](https://www.hotspawn.com/counter-strike/guide/how-to-read-the-economy-in-cs2)
- csdb.gg pages carry a named reviewer and a "reviewed 13 Jul 2026" date and gave the only duration figures I could read — [csdb.gg grenade guide](https://csdb.gg/guides/grenade-guide/)
- The Counter-Strike fandom wiki returned a payment-required error and Liquipedia a forbidden error to automated fetches — [Counter-Strike wiki, Money](https://counterstrike.fandom.com/wiki/Money)
- MetaBot publishes dated rank distributions with its sample size and says they are not Valve's leaderboard — [MetaBot ranks, 29 Nov 2026](https://metabot.gg/en/cs2/ranks)

### Inferences
- Trust order for cards with numbers: (1) game files and Valve notes; (2) measurements from the project's own demos; (3) wiki or community spreadsheets if a person can open them; (4) guide sites, only with a date and only where nothing better exists.
- A small script that re-reads the two game files and the news feed after each patch and diffs them against the numbers in the knowledge cards would keep the number cards current; the three `raw` reads in this note took one command each.
- Guide-site economy tables should be treated as stale by default: three well-kept guides were each wrong on at least one current value.

### Gaps
- SlothSquadron-style community weapon spreadsheets and the wiki pages were not reachable, so their currency was not assessed.
- I did not verify how quickly the SteamTracking mirror follows a patch; the files matched every 2024–2026 change I checked.

## 7. Rank and context dependence

### Takeaway
Coaches and data both say the same thing in bands: up to roughly 10k Premier (FACEIT 4–6) build baseline aim, crosshair placement, positions and simple buy rules; from roughly 10k to 15k (FACEIT 6–8) stop grinding aim and work on movement timing, roles per map, utility plans and decisions; near the top the separators are opening duels and trades. Rating numbers inflate within a season, so advice should be tied to behaviour, not to a fixed rating.

### Cited Findings
- 5k–10k Premier (FACEIT 4–6): learn positions on every map, place the crosshair by pattern, play deathmatch daily, use a few simple buy rules, watch and copy better players — [Dignitas, 12 Mar 2026](https://dignitas.gg/articles/cs2-how-to-actually-climb-the-competitive-ladders)
- 10k–15k Premier (FACEIT 6–8): aim is usually good enough; work on counter-strafe timing and waiting for the shot, choose one or two roles per map, plan utility for your position, and take the initiative more — [Dignitas, 12 Mar 2026](https://dignitas.gg/articles/cs2-how-to-actually-climb-the-competitive-ladders)
- Below high Elo, game sense (positioning, utility, buy decisions) decides more rounds than raw aim; about 15 minutes of aim training a day is enough; bad buys are a silent low-Elo mistake — [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)
- FACEIT level 10 versus levels 5–8 in one product's data: crosshair placement 9.9% better, opening duels won 18.6% more often, trade kills 19.8% more often — [Refrag, 3 Jul 2026](https://refrag.gg/blog/three-stats-that-separate-level-10-faceit-cs2/)
- Plateaus come mostly from repeatable decision errors; fix order: crosshair placement, one-peek discipline, three or four grenades per map, spray discipline, playing the round, reviewing one death per game — [MetaBot, Nov 2026](https://metabot.gg/en/cs2/guides/cs2-common-mistakes-how-to-rank-up)
- Premier colour bands: grey 0–4,999, light blue 5,000–9,999, blue 10,000–14,999, purple 15,000–19,999, pink 20,000–24,999, red 25,000–29,999, gold 30,000+; in a 5,544-player sample on 29 Nov 2026 the median was 8,832, top 25% 13,942, top 10% 18,057, top 1% 23,471 — [MetaBot, 29 Nov 2026](https://metabot.gg/en/cs2/ranks)
- FACEIT levels by Elo: 1 = 100–500, 2 = 501–750, 3 = 751–900, 4 = 901–1,050, 5 = 1,051–1,200, 6 = 1,201–1,350, 7 = 1,351–1,530, 8 = 1,531–1,750, 9 = 1,751–2,000, 10 = 2,001+ — [MetaBot, 29 Nov 2026](https://metabot.gg/en/cs2/ranks)
- Ratings inflate during a season: a tracker of 3.1 million players put 20,000 at the top 10.3% in Sep 2026 against the top 1.5% earlier (search snippet) — [Turbosmurfs](https://turbosmurfs.gg/article/cs2-rank-distribution)
- A rough Premier-to-FACEIT mapping (level 5 ≈ 9–10k, level 8 ≈ 15–17k, level 10 ≈ 20k+) is published without method — [Refrag, 23 Oct 2024](https://refrag.gg/blog/cs2-premier-ranking-vs-faceit-level-how-do-the-two-compare)
- Premier rating moves with team rating differences, not individual performance — [Refrag, Oct 2024](https://refrag.gg/blog/cs2-premier-ranking-vs-faceit-level-how-do-the-two-compare)
- Solo queue versus team: trading is positional and hard to build alone, so organised play is recommended for it — [Refrag, Jul 2026](https://refrag.gg/blog/three-stats-that-separate-level-10-faceit-cs2/)
- In solo queue learn your own high-impact utility instead of expecting it from strangers — [Refrag, 25 Feb 2025](https://refrag.gg/blog/3-ways-to-make-your-cs2-soloq-experience-less-painful)
- A solo player's job is to give information and avoid throwing rounds rather than to control the team; feedback belongs at half-time or after the match (search snippet) — [The Game Haus, 7 Jan 2026](https://thegamehaus.com/gamingg/premier-in-cs2-in-2026-how-to-prepare-for-ranked-and-play-more-consistently/2026/01/07/)
- Higher-rated opponents listen more closely for reloads and steps in clutches — [Dignitas, 2015, CS:GO-era](https://dignitas.gg/articles/tips-for-winning-clutch-rounds)
- Premier's pick-ban and rating pressure make it closer to real competitive play; Competitive suits learning a new map — [csdb.gg, Jul 2026](https://csdb.gg/guides/how-to-get-better-at-cs2/)

### Inferences
- Cards can carry a simple level tag (new / developing / advanced) aligned with the Dignitas bands rather than exact ratings, because a fixed rating drifts by several percentiles within one season.
- Team-dependent advice (set executes, assigned roles, crossfire setups) should be phrased for solo queue as what the single player can do: stay near a teammate, ask for one flash, call utility, play for the trade.

### Gaps
- No coach-authored breakdown for 15k+ Premier or FACEIT 9–10 beyond the Refrag statistics was read.
- Premier percentile data are third-party samples; Valve publishes none.
- The Turbosmurfs and Game Haus points come from search snippets.

## 8. Vocabulary: English jargon and Polish equivalents

### Takeaway
Polish players keep most tactical jargon in English (clutch, retake, post-plant, entry, support, lurker, anchor, force buy, pop flash, wallbang, crossfire, boost, drop) and bend it with Polish endings, often keeping the English spelling ("smoke'a", "flasha", "molotova", "bombsite'u", "rushować", "rotować", "na midzie"); a smaller set is respelled or translated (flesz, molo, smoki, eko, resp, BS, kosa, skaut, digiel, rotacja, runda pistoletowa). I could source only part of the slang the brief lists; the unsourced forms are separated below and need a native check. Machine-translated Polish guide sites are unreliable for slang (one renders "eco round" as "ecological round").

### Cited Findings
English reference glossaries
- A 50-term competitive glossary (anchor, anti-eco, anti-flash, bait, counter-utility, default, dink, dry-peek, exit frag, gamble stack, hero buy, jiggle peek, lit, lurk, pop flash, pre-aim, pre-fire, refrag/trade, reset, retake, rotator, save, tagged, wallbang, whiff and more) — [Refrag, 4 Mar 2024](https://refrag.gg/blog/counter-strike-jargon-50-key-terms-for-competitive-play/)
- A communication glossary grouped into positional, gunfight, round-based and general terms, adding contact, double eco, stack, smoke-defuse, one-tap, spam, spray, hold — [BLAST.tv, 9 May 2024](https://blast.tv/article/key-terms-for-cs2-communication)

Polish forms with a source

| English | Polish form(s) found | Source |
|---|---|---|
| flashbang | "flesz"; formal "granat błyskowo-hukowy" | [Skin.Club PL](https://community.skin.club/pl/artykuly/pistol-round-in-cs2); [GRYOnline economy guide, 2018](https://www.gry-online.pl/poradniki/cs-go/ekonomia/z417246) |
| pop flash | "pop fleshe" (plural, in a translated article) | [bo3.gg PL (search snippet)](https://bo3.gg/pl/news/cs2-pop-flash-setups-strategies-for-self-blind-executes) |
| smoke | "smoke", "granat dymny"; plural "smoki" / "smoków"; "dymek"; "zasłona dymna" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c); [Profilerr PL (search snippet)](https://profilerr.net/pl/rzucanie-smokow-na-inferno-w-cs-2/); [csdb.gg PL](https://csdb.gg/pl/guides/how-to-get-better-at-cs2/) |
| molotov / incendiary | "Mołotow"; "granat zapalający" | [cybersport.pl, 24 May 2024](https://cybersport.pl/365418/pozycz-pan-skina-cs2-z-nowa-aktualizacja-i-waznymi-zmianami-w-ekonomii-oraz-na-vertigo) |
| HE grenade | "nejd" (from "nade"), "granat odłamkowy" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| decoy | "granat pozorujący" | [csdb.gg PL (search snippet)](https://csdb.gg/pl/guides/grenade-guide/) |
| utility | "utility", genitive "utili" / "utilów" | [csdb.gg PL](https://csdb.gg/pl/guides/how-to-get-better-at-cs2/) |
| eco | "EKO" / "ECO"; "runda ekonomiczna" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c); [GRYOnline economy guide](https://www.gry-online.pl/poradniki/cs-go/ekonomia/z417246) |
| force buy / full buy | "forcebuy", "full-buy" (kept in English) | [GRYOnline economy guide](https://www.gry-online.pl/poradniki/cs-go/ekonomia/z417246) |
| pistol round | "runda pistoletowa" | [GRYOnline economy guide](https://www.gry-online.pl/poradniki/cs-go/ekonomia/z417246) |
| save | "save", "oszczędzanie" | [GRYOnline economy guide](https://www.gry-online.pl/poradniki/cs-go/ekonomia/z417246) |
| bombsite | "BS" ("BS A"), "bombsite" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c); [cybersport.pl](https://cybersport.pl/365418/pozycz-pan-skina-cs2-z-nowa-aktualizacja-i-waznymi-zmianami-w-ekonomii-oraz-na-vertigo) |
| spawn | "resp", plural "respy" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| retake | "retake" kept; "odbijanie"; official mode name "Odbijanie" | [Skin.Club PL](https://community.skin.club/pl/artykuly/pistol-round-in-cs2); [cybersport.pl](https://cybersport.pl/391685/kosy-do-zdobycia-z-kontraktow-w-cs2-powraca-takze-tryb-odbijanie) |
| rotation | "rotacja", plural "rotacje" | [Skin.Club PL](https://community.skin.club/pl/artykuly/pistol-round-in-cs2) |
| fake | "Fake" kept in a glossary; "fałszywe ataki" in a translated headline | [Skin.Club PL slang article](https://community.skin.club/pl/artykuly/decoding-cs2-slang) |
| bait | "przynęta"; "Baiting" kept | [Skin.Club PL](https://community.skin.club/pl/artykuly/pistol-round-in-cs2) |
| peeker's advantage | "przewaga wychylającego" | [cybersport.pl](https://cybersport.pl/358999/cs2-z-ogromna-aktualizacja-zmniejszono-przewage-wychylajacego-dodano-wyscig-zbrojen) |
| choke point | "wąskie gardło" | [Skin.Club PL](https://community.skin.club/pl/artykuly/pistol-round-in-cs2) |
| defuse kit | "DEF"; "zestaw do rozbrajania"; "narzędzia do rozbrajania bomby" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| planted / defused | "podłożona" / "rozbrojona" | [cybersport.pl](https://cybersport.pl/365418/pozycz-pan-skina-cs2-z-nowa-aktualizacja-i-waznymi-zmianami-w-ekonomii-oraz-na-vertigo) |
| armour, helmet | "kevlar", "kamizelka", "hełm" | [GRYOnline economy guide](https://www.gry-online.pl/poradniki/cs-go/ekonomia/z417246) |
| knife | "kosa", plural "kosy" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| Desert Eagle | "deagle", "digiel", "digielek" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| SSG 08 | "scout", "skaut" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| AWP | "AWP", "OP" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| headshot | "HS" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| ace, clutch, rush, boost | "ACE" / "AS", "clutch", "rush", "boost" / "boostowanie" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| smurf, cheater | "smurf" / "smerf"; "cheater", "WH", "hax" | [GRYOnline glossary](https://www.gry-online.pl/poradniki/cs-go/slownik-skrotow-i-terminow/z51674c) |
| crosshair | "celownik", "crosshair" | [csdb.gg PL](https://csdb.gg/pl/guides/how-to-get-better-at-cs2/) |
| spray control | "kontrola serii" | [csdb.gg PL](https://csdb.gg/pl/guides/how-to-get-better-at-cs2/) |
| demo, tilt, rank | "demo" / "demówek", "tilt", "ranga" | [csdb.gg PL](https://csdb.gg/pl/guides/how-to-get-better-at-cs2/) |
| Silver rank | "silver" ("wyjść z silvera") | [Steam discussions, Polish](https://steamcommunity.com/app/730/discussions/search/?q=porady&sort=time) |
| roles | AWPer "snajper", entry "otwierający", support "wspierający", lurker "zwiadowca", IGL "lider" given only as glosses next to the English words | [Skin.Club PL slang article](https://community.skin.club/pl/artykuly/decoding-cs2-slang) |
| Wingman, Arms Race, Armory | "Skrzydłowy", "Wyścig Zbrojeń", "Zbrojownia" (official mode and feature names) | [cybersport.pl](https://cybersport.pl/358999/cs2-z-ogromna-aktualizacja-zmniejszono-przewage-wychylajacego-dodano-wyscig-zbrojen) |

Further forms from articles written in Polish (how the words are actually inflected)

| English | Polish form(s) found | Source |
|---|---|---|
| molotov | "molo" (given as the Polish for "molly"), "mołotow"; written "molotova", "molotovów" | [GRYOnline beginner tips, 8 Jan 2016](https://www.gry-online.pl/opinie/counter-strike-global-offensive-porady-jak-zaczac-przygode-z-popu/o-czym-pamietac-w-trakcie-meczu/z537b9); [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| flash | "flash" with Polish endings: "flasha", "flashy", "flashami" | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| smoke | "smoke'a", "smoke'ów"; verb "zadymić" (to smoke off) | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| HE grenade | "nade / HE", "granat wybuchowy" | [GRYOnline beginner tips, 2016](https://www.gry-online.pl/opinie/counter-strike-global-offensive-porady-jak-zaczac-przygode-z-popu/o-czym-pamietac-w-trakcie-meczu/z537b9) |
| rotate | verb "rotować" | [GRYOnline beginner tips, 2016](https://www.gry-online.pl/opinie/counter-strike-global-offensive-porady-jak-zaczac-przygode-z-popu/o-czym-pamietac-w-trakcie-meczu/z537b9) |
| rush | "rush A/B"; verb "rushować", "rushują" | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| fake | "fake push", "fake-push" (English spelling) | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| fake (general slang) | "fejk" exists in a Polish slang dictionary with non-gaming senses (imitation, false information, fake profile) | [miejski.pl](https://www.miejski.pl/slowo-fejk) |
| bomb site / the plant | "plant" used as a place: "Plant A", "w stronę planta" | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| spawn | "spawn", genitive "spawnu" (beside "resp") | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| map areas | English callouts inflected: "na midzie", "midem", "longa", "longiem", "przez short" | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| information | "info" ("daje info") | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| pincer / split | "kleszcze" ("w kleszcze z dwóch stron") | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| carry | verb "carrować" | [Profilerr PL, 1 Nov 2024](https://profilerr.net/pl/top-6-taktyk-i-porad-na-dust2-w-cs-2/) |
| clutch, ace | "clutch", plural "clutche", "clutchy", "clutchów"; "ace'a" | [Profilerr PL, 15 Jul 2026](https://profilerr.net/pl/najlepsze-clutche-csgo-cs2/) |
| retake, post-plant, bombsite, push | "retake", "post-plant", "bombsite'u", "pushe" (kept in English, Polish endings after an apostrophe) | [Profilerr PL, 15 Jul 2026](https://profilerr.net/pl/najlepsze-clutche-csgo-cs2/) |
| AWPer, armour, flick, crossfire, wallbang, no-scope, spray, teammate, frag, game sense | "AWPer'a", "kevlaru", "flicki", "crossfire'y", "wallbangami", "no-scope'y", "sprayowania", "teammate'owie", "frag", "game sense" | [Profilerr PL, 15 Jul 2026](https://profilerr.net/pl/najlepsze-clutche-csgo-cs2/) |
| camp | verb "kampić" (tagged counter-strike; pejorative), noun "camper" | [miejski.pl](https://www.miejski.pl/slowo-kampić) |
| drop request, headshot, nice shot | "drop / need", "HS / head", "ns" | [GRYOnline beginner tips, 2016](https://www.gry-online.pl/opinie/counter-strike-global-offensive-porady-jak-zaczac-przygode-z-popu/o-czym-pamietac-w-trakcie-meczu/z537b9) |
| eco rounds (stat label) | "Rundy eko" (search snippet) | [bo3.gg PL team page](https://bo3.gg/pl/teams/antidaun) |
| kills, recoil, crosshair, config | "fragów", "odrzut", "celownik", "config" | [GRYOnline CS2 guide, updated 3 Sep 2025](https://www.gry-online.pl/poradniki/counter-strike-2/) |

- English terms a Polish-language slang article leaves untranslated: drop, one-tap, clutch, ace, boost, half buy, force buy, fake, baiting, retake, rotating, prefire, pop flash, wallbang, one-way smokes, ninja defuse, dink, anchor, rifler, caller, spray control, double peek, nade stack — [Skin.Club PL slang article](https://community.skin.club/pl/artykuly/decoding-cs2-slang)
- The same article translates "eco round" as "runda ekologiczna", an evident mistranslation of "economy" — [Skin.Club PL slang article](https://community.skin.club/pl/artykuly/decoding-cs2-slang)
- Polish academic work on gamer language exists (a study of CS:GO players' vocabulary as a community marker, and a doctoral thesis on the sociolect of Polish video gamers), found by search but not readable as text — [University of Łódź repository listing](https://repozytorium.uni.lodz.pl/handle/11089/26150)

### Inferences
- Query understanding should treat these as the same token family: flash / flasha / flashy / flashami / flesz / flesze / flesza / fleszem / sfleszowany; smoke / smoke'a / smoke'ów / smok / smoki / smoka / smoków / dymny / dymek / zadymić; molotov / molotova / mołotow / molotow / molo / molly; eco / eko; fake / fake push / fejk; trade / trejd; retake / odbicie / odbijanie; rotate / rotacja / rotować / rotka; rush / rushować; spawn / resp; bombsite / bombsite'u / BS / site / plant; kit / def / zestaw; camp / kampić. Polish inflection, apostrophe endings and missing diacritics ("wyjsc", "cwiczyc") matter more than the choice of root, so matching should lemmatise or use character n-grams rather than exact tokens.
- Two spelling habits coexist and both must be handled: English spelling with Polish endings (smoke'a, flasha, bombsite'u, clutchów — the habit in the two Polish-written Profilerr articles) and phonetic respelling (flesz, skaut, digiel, smerf, nejd, eko, resp, molo — the habit in the GRYOnline glossaries). This makes the still-unsourced respellings in the brief (trejd, klacz, sejw, bajt, pik) plausible, but plausibility is not a source.
- Because tactical nouns stay English in Polish speech, a Polish answer that says "retake", "entry", "support", "anchor", "clutch", "force", "pop flash" will sound natural; translating them ("otwierający", "zwiadowca") will not.

### Gaps
- Not sourced in a Counter-Strike context after targeted searches (taken from the brief or common usage; needs confirmation by a Polish player or a caster transcript): "dymny" as a noun, "fejk" / "fejkować" as a CS term (only the general slang sense was found), "trejd" / "trejdować" / "strejdować", "wejście" for entry, "klacz" for clutch, "pistoletówka", "antyeko", "sejw" / "sejwować", "bajt" / "bajtować", "pik" / "wypikować", "lurkować", "rotka", "splantować", "defić", "kombinerki" (kit), "paka" (bomb), "awka" (AWP), "kałach" (AK), "emka" (M4), "hedszot", "lołek" / "low", "dropnij", "fors" / "forsik", "ful". Searches for "antyeko", "trejd", "klacz" and the weapon nicknames returned nothing relevant.
- No Polish caster or streamer glossary (Izak or others), no cybersport.pl match report and no Polish forum thread with tactical slang was retrieved; search returned only patch news from Polish outlets. Spoken caster usage may differ from the written forms above.
- Valve's official Polish strings for grenades and equipment were not available in the tracked game files.
- Most Polish pages found (Skin.Club, csdb.gg, bo3.gg, Profilerr) appear to be translations of English articles, so their vocabulary shows what is understood, not necessarily what players say.

## 9. Best general coaching sources (2024–2026)

### Takeaway
For card writing the most useful written sources are Refrag's blog (drill-oriented, some statistics), ProSettings' evergreen guides (communication, clutch, beginner, economy; kept updated), Dignitas' guide archive (deep concept pieces, many CS:GO-era, plus 2025–2026 CS2 articles), Hotspawn's January 2026 side guides, and MetaBot/csdb.gg for dated reference pages. Every one of them is commercial or sponsored content, so they are sources for principles, not for numbers.

### Cited Findings
- Refrag blog: role definitions, entry mistakes, retake tips, AWP habits, counter-strafing, solo queue, aim training, and a July 2026 data piece comparing FACEIT levels; consistently promotes its own training modes — [Refrag blog example](https://refrag.gg/blog/three-stats-that-separate-level-10-faceit-cs2/)
- Refrag Coach shows what an automated reviewer reports and how it words advice (mistake, "why" with a baseline, lesson, drill, test) — [Refrag Coach](https://refrag.gg/coach/)
- ProSettings: beginner guide (15 tips), communication guide, clutch tips, economy guide, each with author and last-modified date (Oct–Dec 2025) — [ProSettings communication guide](https://prosettings.net/blog/communication-in-cs2-guide/)
- Dignitas: long concept guides on trading, defaults, afterplant, anti-eco, CT rotations (2016–2018) and CS2 pieces on peeking (Jun 2026), climbing by rank band (Mar 2026) and economy (Sep 2025) — [Dignitas peeking guide](https://dignitas.gg/articles/cs2-how-to-improve-your-peeks)
- Hotspawn: T-side and economy guides dated January 2026 with a clear round agenda and tempo framework — [Hotspawn T-side guide](https://www.hotspawn.com/counter-strike/guide/how-to-play-t-side-in-cs2)
- BLAST.tv: short editorial explainers on roles (2023) and communication terms (2024) — [BLAST.tv terms](https://blast.tv/article/key-terms-for-cs2-communication)
- csdb.gg: knowledge-base pages with a named reviewer and review date (13 Jul 2026) covering routine, grenades, defusing and mechanics, available in Polish translation — [csdb.gg routine guide](https://csdb.gg/guides/how-to-get-better-at-cs2/)
- MetaBot: dated rank tables and a November 2026 "why you're stuck" guide — [MetaBot guide](https://metabot.gg/en/cs2/guides/cs2-common-mistakes-how-to-rank-up)
- Leetify: its blog article on retakes is CS:GO-era, but its pro hub carries 2026 Major player statistics — [Leetify blog](https://leetify.com/blog/which-bombsite-is-the-easiest-to-retake/)
- YouTube and video: community replies recommend WarOwl and NadeKing for new players — [Steam discussion, Sep 2024](https://steamcommunity.com/app/730/discussions/0/4765459117311684761)
- A coach-style guide recommends studying professional FACEIT point-of-view videos (donk, kyousuke, m0NESY) for crosshair placement and positioning — [Dignitas, 12 Mar 2026](https://dignitas.gg/articles/cs2-how-to-actually-climb-the-competitive-ladders)
- Refrag recommends starting from EliGE's published warm-up routine — [Refrag aim guide, Dec 2024](https://refrag.gg/blog/cs2-aim-training-guide/)
- karrigan has published demo reviews of community FACEIT matches on YouTube (search snippet) — [Dot Esports](https://dotesports.com/?p=989049)
- A January 2026 list of CS2 YouTube channels exists in English and Polish (search snippet; includes the channel Matz) — [Skin.Club](https://community.skin.club/en/articles/best-cs2-youtube-channels)
- Polish-language material found: GRYOnline's CS2 guide (basics), cybersport.pl patch coverage in Polish, and translated guide sites (Profilerr, Skin.Club, csdb.gg, bo3.gg) — [GRYOnline CS2 guide](https://www.gry-online.pl/poradniki/counter-strike-2/)

### Inferences
- Suggested use: Refrag and BoostRoom-type lists for mistake taxonomies and wording of feedback; ProSettings for communication and clutch cards; Dignitas for concept cards (check every number against section 4 or 5); Hotspawn for round structure; Valve notes and game files for anything numeric.
- Because all written sources paraphrase the same conventional wisdom, cards can be written in the project's own words with two or three supporting URLs each, which also keeps clear of copyright concerns.

### Gaps
- No book on Counter-Strike tactics or coaching was found.
- Coach VOD-review channels (for example voo-style reviews) and Polish YouTube or Twitch educators could not be verified; search returned only generic lists and nothing Polish-specific.
- HLTV, Dust2.us, Pley.gg and TotalCS were not read; Liquipedia and the wiki blocked automated access.
