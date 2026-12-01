# Structured and machine-readable data sources and tooling for a CS2 coaching knowledge base (Ancient and Anubis), state as of 30 November 2026

Reading notes for the report writer:

- "Verified" means I read the page itself on 30 Nov 2026. "Snippet only" means the text came from a search-result summary and the page itself could not be opened (blocked, 403/404 or login wall). Snippet-only items are marked.
- Legal analysis is out of scope here; I only record the licence or terms each source states.
- Map-version warning that affects every source below: Anubis left Active Duty on 16 July 2025 and returned on 21 January 2026 with layout changes (see key question 3). Anything positional about Anubis from before 21 Jan 2026 needs re-checking.

## 1. Grenade lineup databases: what exists, fields, API/export, terms, map updates, open-licensed datasets

### Takeaway
No lineup site offers a documented API, export or open licence; the only machine-readable, reusable lineup sources are (a) Valve's own map guides shipped in the game's annotation format, (b) small MIT-licensed community annotation repositories, and (c) lineups mined from demos with your own code, which two public projects (SteamAnalyst and cs2-meta-engine) already do with a simple "group identical throws" method. csnades.gg is the largest human-curated library (146 Ancient, 155 Anubis) but is video-first with no stated reuse terms.

### Cited Findings

Catalogue (lineup sources)

| Source | Ancient / Anubis coverage | Data fields | API / export | Stated licence or terms | Freshness / map updates |
|---|---|---|---|---|---|
| csnades.gg | Ancient 146, Anubis 155 "nades"; site total advertised 1,434 video tutorials (943 smokes, 215 molotovs, 169 flashes, 65 HE) | Grenade type, side, technique icons (jump, left/right/both click), video per lineup; no setpos or coordinates shown on the landing page | None mentioned | No terms-of-service link found; footer has Privacy policy, Contact, Advertise only | "NEW" and "updated" tags, no dates — [csnades.gg](https://csnades.gg/) |
| SteamAnalyst lineups | 7 "Valve official" lineups per map for both Ancient and Anubis; plus demo-mined lineups: 553 from 9 Ancient demos (6 pro matches), 96 from 2 Anubis demos | Stand text, aim text, throw type (jump throw, click), radar position, landing position, full `setpos x y z;setang pitch yaw 0` line | No lineup API seen on the page | Terms: personal use only; no republication, redistribution, derivative works or incorporation "into any information retrieval system" other than for personal use | Demo-mined library "grows with every demo" — [Ancient page](https://www.steamanalyst.com/lineups/ancient), [Anubis page](https://www.steamanalyst.com/lineups/anubis), [Terms](https://www.steamanalyst.com/terms) |
| csdb.gg lineups | 15 per map (Ancient: 6 smokes, 3 flashes, 3 molotovs, 3 HE; Anubis: 6 smokes, 4 flashes, 3 molotovs, 2 HE), plus "essentials" and "utility sequences" | Not stated on the index page | Footer links a "Developer API" and "Embeds"; contents not documented on the page | Terms say original content belongs to the site owner; no reuse licence stated | "Last reviewed on 4 July 2026"; page tracks later CS2 updates (latest 4 Aug 2026) and tells readers to re-check lineups near changed geometry — [csdb.gg lineups](https://csdb.gg/lineups/), [csdb.gg terms](https://csdb.gg/terms/) |
| Refrag NADR / Utility Hub | "Preloaded lineups for common spots on every Active Duty map"; count per map not published | In-game: throw position (player model marker), jump-throw toggle, replay; Utility Hub: map overlay markers plus video | None mentioned; users save own lineups via chat commands | Subscription product (NADR on any tier, Utility Hub on Competitor tier) | Blog post dated 14 Jul 2026 — [Refrag blog](https://refrag.gg/blog/getting-started-with-nadr-utility-hub) |
| scope.gg grenade predictor | Interactive 2D map of throw spots and landing points with preview, airtime and practice presets | UI only | No API or export found | Not examined | Not examined — [scope.gg](https://scope.gg/grenade-predictor) |
| Valve in-game map guides (annotations) | Shipped with the game; SteamAnalyst counts 7 official lineups each for Ancient and Anubis | Three nodes per lineup: standing position, aim marker, destination (with `DistanceThreshold`); text instructions; grenade types smoke, flash, he, fire, decoy | Local files in the game's `annotations` folder; `annotation_*` console commands create, save and reload | Valve game content; no open licence stated | Valve updates them with the game — [kellran/annotations README](https://github.com/kellran/annotations), [SteamAnalyst](https://www.steamanalyst.com/lineups/ancient) |
| ReneRebsdorf/CS2-annotations | Curated community lineups in Valve's annotation format; map list not shown on the repo page | Same annotation format (standing positions, aim targets) | Git repository and Steam Workshop collection | MIT | 105 commits, 22 stars; last commit date not visible — [GitHub](https://github.com/ReneRebsdorf/CS2-annotations) |
| kellran/annotations | Fork of the above | Same | Git repository, release zip | LICENSE file present, type not visible | 64 commits — [GitHub](https://github.com/kellran/annotations) |
| Twoos123/cs2-meta-engine | Mines lineups from whatever demos the user supplies | Throw position, stand position, angle, technique (stand, walk, run, crouch, jump, running-jump), click type, impact rank | Open-source code | No licence stated on the repo page | 68 commits, 9 stars — [GitHub](https://github.com/Twoos123/cs2-meta-engine) |

Other facts

- SteamAnalyst states its official lineups are "Valve's own": positions, angles and instructions come from the grenade guides the game ships for the map, not from community guides — [SteamAnalyst Ancient](https://www.steamanalyst.com/lineups/ancient)
- SteamAnalyst's demo-mined lineups are built from every grenade's exact release spot and view angle, "grouped when the same throw lands in the same place again"; a throw is shown once it has been seen twice — [SteamAnalyst Ancient](https://www.steamanalyst.com/lineups/ancient)
- A search snippet of the SteamAnalyst index reported 1,147 demo-mined lineups from 22 demos across all maps — [SteamAnalyst lineups index](https://www.steamanalyst.com/lineups) (snippet only; index page returned 403 to the fetcher)
- Valve added `annotation_*` console commands for creating, saving and loading map guide nodes (stored in `/annotations/`) together with a first Train guide; this appears in mirrors of Valve's release notes — [pricempire update mirror](https://pricempire.com/cs2-updates/counter-strike-2-update-88623360) (snippet only), [win.gg explainer](https://win.gg/heres-how-to-use-and-create-map-guides-in-cs2/)
- A March 2026 update reportedly enabled limited map guides in Competitive and Retakes (first 5 rounds of a half, 30 nodes maximum) and added "minimal starter map guides for all Active Duty maps", with `sv_allow_annotations_access_level` 0/1/2 — [pricempire update mirror](https://pricempire.com/cs2-updates/counter-strike-2-update-62847236) (snippet only; page returned 403)
- The 21 Jan 2026 update let players load map guides in online Casual and Retakes games through the ESC menu — [dust2.us](https://www.dust2.us/news/69852/revamped-anubis-movement-improvements-two-new-care-packages-go-live-in-january-21st-cs2-update)
- Community annotations are installed by placing files under `...\Counter-Strike Global Offensive\game\csgo\annotations`, enabling `sv_allow_annotations 1`, and ticking "Load Map Guide" in Practice; `annotation_save` and `annotation_reload` are the documented commands — [kellran/annotations](https://github.com/kellran/annotations)
- cs2-meta-engine's README says the game no longer emits a `grenade_thrown` event, so throws are rebuilt from the grenade's flight path, and that this matched the real event on all 5,003 throws in its reference pro demos — [cs2-meta-engine](https://github.com/Twoos123/cs2-meta-engine)
- Sub-tick and jump throws: early CS2 made jump throws inconsistent; Valve's 8 Nov 2023 update fixed a jump-height inconsistency when a movement key was pressed right after jumping — [blast.tv](https://blast.tv/article/cs2-update-nov-8th), [blast.tv on the original problem](https://blast.tv/article/cs2-new-update-october-18th)
- A general search for an open-licensed CS2 lineup dataset on GitHub found none besides the annotation repositories above; `MaikKlein/csgo-pro-nades` is MIT but CS:GO-era and its contents were not confirmed — [ecosyste.ms listing](https://awesome.ecosyste.ms/projects/github.com%2Fmaikklein%2Fcsgo-pro-nades)

### Inferences
- The realistic machine-readable lineup inputs for a public repository are: Valve's shipped guides (authoritative names and coordinates, but Valve content, so store derived facts rather than the files), the MIT annotation repository, and lineups mined from the team's own demos. Lineup websites should be treated as human references to link to, not as data to ingest.
- The Valve annotation format already contains exactly the fields a lineup card needs (stand position, aim point, landing point with tolerance radius, grenade type, text instruction), so it is a sensible internal schema for mined lineups too.
- Because Valve ships "starter" guides for Active Duty maps, a lineup that appears both in Valve's guide and as a dense cluster in the team's demos can be labelled "standard" with two independent supports.
- Site counts differ by an order of magnitude (7, 15, ~150 per map) because they measure different things: official starter set, editorial essentials, and exhaustive community library.

### Gaps
- Leetify's lineup or utility content and tracker.gg's lineup pages ([tracker.gg](https://tracker.gg/cs2/lineups)) were not examined.
- csgonades.com and "cs2util" were not found in searches; I could not confirm whether csgonades.com still exists separately from csnades.gg.
- I did not open Valve's shipped annotation files themselves, so the exact file names, KV3 layout and the precise count of official Ancient and Anubis lineups rest on SteamAnalyst's statement (7 each) and the community README.
- The two Valve release-note items above were seen only in search snippets; verify against Valve's own release notes before quoting dates.
- No source found stating that current CS2 lineups are fully tick-rate independent; only the 2023 jump-throw fix is documented.
- YouTube lineup channels and workshop practice maps were not surveyed as data sources (they are video or map content with no structured export).

## 2. Pro match statistics and APIs: what each exposes and under which terms

### Takeaway
None of the stats services gives freely reusable, map-zone-level data: HLTV has no API and its terms (effective 27 Jan 2025) forbid scraping and data mining; Leetify's public API forbids building datasets (8-hour cache limit); FACEIT, PandaScore, GRID, Abios and LiquipediaDB are keyed or commercial and expose match and round results, not plant spots or zone statistics. Site hit rates, plant locations and zone win rates have to be computed from demos.

### Cited Findings

Catalogue (statistics services and APIs)

| Service | What it exposes | Access and limits | Stated terms | Ancient / Anubis map-level data |
|---|---|---|---|---|
| HLTV.org | Match pages, map stats, pick/ban, demos via web pages only | No official API; Cloudflare bot check blocked an automated read of the stats page on 30 Nov 2026 | Terms effective 27 Jan 2025, clause 2.2: users may not "commercially exploit the Website or any of its content", may not "conduct, facilitate or organize data mining or web scraping", and may not build a similar or competitive product; clause 3.2 requires a licence for business use | Map counts, side win rates and pick/ban exist on the stats pages (not machine-readable) — [HLTV terms](https://www.hltv.org/terms) |
| Unofficial HLTV scrapers (`gigobyte/hltv` npm, others) | Scraped match, team, player and stats data | MIT code licence; the package warns that abuse "will likely result in an IP ban" because of Cloudflare | Code licence does not cover HLTV content | Whatever the HTML shows — [npm hltv](https://npmjs.com/package/hltv), [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fgigobyte%2Fhltv) |
| FACEIT Data API | `GET /matches/{id}` (rosters, results, `demo_url` array), `GET /matches/{id}/stats` (per-round, per-player), player history, hub and championship match lists | API key; 429 responses documented but no numeric limit on the page | "License: Property of FACEIT LTD" | Match and player level only; no zone or plant-spot data — [FACEIT Data API](https://docs.faceit.com/docs/data-api/data/) |
| FACEIT Downloads API | `POST /download/v2/demos/download` turns a `resource_url` into a signed demo URL | Application form, expected response time 30 days; exclusive access token with Downloads scope | Storage and redistribution terms not stated on the guide page | Demo files — [FACEIT Downloads API guide](https://docs.faceit.com/getting-started/Guides/download-api) |
| Leetify Public API | Player and match data with Leetify ratings; docs at api-public-docs.cs-prod.leetify.com; keys from leetify.com/app/developer | Rate limits unspecified; key gives higher limits | Guidelines (20 Jul 2025): cache at most 8 hours; no "historical records, archives, or datasets"; must show "Data Provided by Leetify" logo and link; may not rename or recalculate metrics. Since a privacy update the API returns data only for registered Leetify users | No map-level aggregates in the API — [Leetify guidelines](https://leetify.com/blog/leetify-api-developer-guidelines), [privacy update](https://leetify.com/blog/privacy-updates-to-our-api-and-profiles), [Rust client README](https://docs.rs/crate/leetify/0.1.1/source/README.md) |
| Leetify Data Library | Sections "Distributions", "Players", "Maps" (aggregate statistics) | Login required to view | Terms page not readable without login | Likely has map statistics; not verified — [Leetify data library](https://leetify.com/data-library) |
| GRID | Official tournament data (series state, events) under agreements with rights holders | As of 30 Nov 2026 the Open Access URL redirects to a commercial "Plans" page; plans are "commercial and custom-priced"; free Data Portal access is mentioned only for professional LoL and VALORANT teams; contact form lists "AI / Research" and "Developer" as enquiry types | Data licensed per agreement | Official round and event data for covered events; not public — [grid.gg/open-access (redirects to plans)](https://grid.gg/open-access/) |
| PandaScore | Fixtures, results, historical and live stats | Fixtures plan 1,000 requests/hour; historical and live plans 10,000 requests/hour; a changelog entry adds a 60 requests/minute cap on the free tier | Stats plans not permitted for betting customers; data coverage per plan is on the pricing page | Map results; map-level detail depends on paid plan — [PandaScore limits](https://developers.pandascore.co/docs/rate-and-connections-limits), [changelog](https://developers.pandascore.co/changelog/updated-free-tier-rate-limits), [pricing](https://pandascore.co/pricing) |
| Abios (Sportradar) | REST and WebSocket fixtures, live state, historical stats | Custom pricing through sales | Rights acquired per tournament or publisher; terms and granularity vary | Not public — [Abios packaging](https://abiosgaming.com/packaging) |
| Liquipedia MediaWiki API | Wiki page content (tournaments, rosters, map pool history) | 1 request per 2 seconds; `action=parse` 1 per 30 seconds; custom User-Agent with contact details; gzip; single IP | Content CC BY-SA 3.0 with attribution; automated access to rendered HTML pages is prohibited; the MediaWiki API is intended for editing use and other uses are pointed to the data API | Tournament and map results, no positional data — [Liquipedia API terms](https://liquipedia.net/api-terms-of-use) |
| LiquipediaDB API | Structured match and tournament data | Access on approved request; plan-specific rate limits; no key sharing | Same attribution requirement | Match results by map — [Liquipedia API terms](https://liquipedia.net/api-terms-of-use), [Help:LiquipediaDB](https://liquipedia.net/hub/Help:LiquipediaDB) |
| Steam Web API (`ICSGOPlayers_730/GetNextMatchSharingCode`) | Next match share code for a user, given `steamid`, `steamidkey` (user's match-history authentication code) and `knowncode` | Steam Web API key plus per-user auth code; HTTP 202 with "n/a" when the known code is the newest | Valve API terms (not examined) | Only share codes; demo download needs the Game Coordinator — [Valve developer wiki](https://developer.valvesoftware.com/wiki/Counter-Strike:_Global_Offensive_Access_Match_History), [Leetify share codes](https://leetify.com/blog/share-codes/) |
| bo3.gg | News articles with per-event map pick rate and side balance; player map pages | No public API found | Not examined | Article-level statistics only — [bo3.gg Austin Major example](https://bo3.gg/news/cs2-austin-major-stage-3-maps-pickrate-and-side-balance) |

Other facts

- FACEIT moved demo access behind a paid model in February 2024; Leetify stopped processing new FACEIT demos on 11 March 2024 and estimated the API cost at about EUR 270k per year; ESL FACEIT Group said it planned to offer API access at cost based on usage — [dust2.us](https://www.dust2.us/news/45779/update-leetify-halts-processing-faceit-demos-due-to-expensive-api-changes)
- An example of the kind of map-level fact that circulates without a reusable source: FACEIT-published "Season 8 Matchmaking" plant-site shares put Ancient at 40.9% A / 59.1% B and Anubis at 46.1% A / 53.9% B; the article gives no sample size or date range — [skin.club news](https://community.skin.club/en/news/in-cs2-matchmaking-the-bomb-is-more-often-planted-on-a)
- GRID's help centre lists Open Platform rate limits of 180 requests/minute overall and 6 per minute per series for Series State, and 20 per minute for Central Data — [GRID help centre](https://grid.helpjuice.com/2283003) (snippet only; tier and currency not confirmed)
- GRID announced a free "Open Platform" in February 2022 — [European Gaming](https://europeangaming.eu/portal/latest-news/2022/02/22/109705/grid-esports-announces-grid-open-platform-and-provides-free-access-to-official-gaming-data/)

### Inferences
- For a public repository whose coach may only state verifiable numbers, third-party APIs are a poor fit: the ones with the richest data (Leetify, GRID, HLTV) explicitly restrict storage, redistribution or automated collection. Their role is at most an external link ("see HLTV map stats"), not ingested content.
- The single widely quoted plant-site statistic found (Ancient 59.1% B, Anubis 53.9% B) lacks sample size and dates, which illustrates why self-computed statistics with stated n, date range and skill level are more useful for a verifier than quoted figures.
- Liquipedia (CC BY-SA 3.0) is the only source in this group with an open content licence, and it is useful for slow-changing context such as map pool history and tournament results rather than tactics.

### Gaps
- GRID Open Access for CS2: search snippets describe a free, non-commercial programme for students and developers with historical CS2 data, but the live page now redirects to commercial plans; whether the programme still accepts applications in November 2026 is unconfirmed. Ask GRID directly.
- HLTV side win rates and pick/ban numbers for Ancient and Anubis could not be read (Cloudflare challenge).
- FACEIT Data API numeric rate limits and data storage terms were not found on the pages read.
- Leetify Data Library contents, sample sizes and reuse guidelines are behind a login.
- scope.gg and bo3.gg API availability: nothing documented was found; absence is not confirmed.
- Valve's Steam Web API terms of use were not read.

## 3. Pro demos: where to get them, sizes, terms, and how many Ancient and Anubis demos exist for 2025 to 2026

### Takeaway
Pro demos are downloadable by hand from HLTV match pages (one archive per series) and, since March 2026, viewable inside Refrag through an official HLTV partnership, but HLTV's terms forbid scraping and no open bulk source survives: the one large Hugging Face demo collection found now returns 404. Volume is not the constraint (thousands of pro maps on each of Ancient and Anubis since 2025); the Anubis rework of 21 January 2026 is.

### Cited Findings
- HLTV match pages offer a "GOTV Demo" download that delivers one archive containing every map of the series — [SteamAnalyst demo page](https://www.steamanalyst.com/demo?map=1&pro=2398774) (snippet only), [csdb.gg guide](https://csdb.gg/blog/guides/how-to-download-and-watch-a-cs2-demo)
- HLTV terms (effective 27 Jan 2025) prohibit data mining and web scraping "in relation to the Website and/or any of the content" and commercial exploitation of content — [HLTV terms](https://www.hltv.org/terms)
- cs2-meta-engine documents that HLTV blocks automated server-side requests; the project does not bypass this and instead has users download demos in their own browser through an extension — [cs2-meta-engine](https://github.com/Twoos123/cs2-meta-engine)
- Refrag announced an "official partnership with HLTV" on 13 March 2026: HLTV demos appear in a dedicated tab, with stats on the Player tier and 2D viewer or round re-creation on the Competitive tier; no export or API is mentioned — [Refrag blog](https://refrag.gg/blog/hltv-demos-now-available-on-refrag)
- Maps played in 2025 per HLTV, as of 2 May 2025: Ancient 1,433, Mirage 1,225, Anubis 1,078, Dust2 1,072, Nuke 1,055, Inferno 832, Train 486 — [dust2.us](https://www.dust2.us/news/60928/train-is-cs2s-least-played-map-in-2025-by-a-large-margin)
- As of 1 April 2025 the counts were Ancient 1,145 and Anubis 862 — [dust2.us Q1 2025](https://www.dust2.us/news/59709/which-cs2-maps-are-the-most-played-after-the-first-quarter-of-2025)
- Map pool history: Anubis was dropped on 16 July 2025 (Overpass in), returned on 21 January 2026 (Train out), and the Season 5 rotation of 8 July 2026 lists Cache replacing Overpass; Ancient stayed in the pool throughout — [csdb.gg pool history](https://csdb.gg/map-meta/teams/)
- Anubis returned with layout changes on 21 Jan 2026: mid bridge drop moved closer to Mid Doors and the doors reversed; a hole added between the E-box and the back of B; A-site crates moved up the steps onto the Walkway and scaffolding added to a pillar — [dust2.us](https://www.dust2.us/news/69852/revamped-anubis-movement-improvements-two-new-care-packages-go-live-in-january-21st-cs2-update)
- Valve announced the Anubis return on 9 January 2026 for Premier Season 4 — [esports.gg](https://esports.gg/news/counter-strike-2/anubis-back-cs2-premier-season-4/)
- File size reference: demoparser2's benchmark set is 50 demos totalling 4.6 GB, mixed matchmaking, FACEIT and HLTV (about 92 MB each) — [demoparser2 README](https://github.com/LaihoE/demoparser)
- Valve matchmaking demo links expire one month after the match; CS Demo Manager shows the last 8 matches from the Game Coordinator and needs Steam running; its in-app FACEIT downloads are disabled because FACEIT moved downloads to a private API — [CS Demo Manager docs](https://cs-demo-manager.com/docs/guides/downloads)
- A Hugging Face dataset `KEDevO/CounterQuant-CS2-Demos` was indexed as raw `.dem` files for Tier 1 and Tier 2 pro matches (last updated 20 May 2026 per the search index), but on 30 Nov 2026 the page returns 404/401 — [Hugging Face URL](https://huggingface.co/datasets/KEDevO/CounterQuant-CS2-Demos)

### Inferences
- Rough volume estimate (my extrapolation, not a sourced count): at the early-2025 rate of about 350 Ancient and 270 Anubis maps per month on HLTV, Ancient has on the order of 7,000 to 8,000 HLTV-listed maps for January 2025 to November 2026. Anubis was in the pool for about 6.5 months of 2025 and about 10 months of 2026, giving on the order of 4,000 to 4,500, of which roughly 2,500 to 3,000 are on the reworked layout. HLTV counts include lower tiers and not every listed map has a downloadable demo, so the usable number is lower.
- A few dozen hand-downloaded pro series per map would already exceed the team's private corpus in grenade throws and would give a "pro reference" tier next to the matchmaking/FACEIT tier, without any automated download.
- The disappearance of the Hugging Face demo collection suggests bulk redistribution of pro demos is unstable; do not build a pipeline that depends on a third-party mirror.
- For Anubis, demos must be partitioned at 21 Jan 2026. Statistics for mid, B back site and A site computed across that boundary would mix two layouts.

### Gaps
- Exact HLTV counts of Ancient and Anubis maps for all of 2025 and 2026 (the stats page was behind a bot check).
- Typical size of an HLTV series archive and of a single pro CS2 demo was not found in a citable source.
- Tournament organisers' own demo portals (ESL, BLAST, PGL) and their terms were not surveyed.
- FACEIT demo retention ("30 days") appears only in a third-party snippet, not in FACEIT's documentation.
- Who owns rights in a demo file and whether statistics derived from manually downloaded demos may be published is a legal question left to the legal researcher.
- Ancient geometry changes during 2025 to 2026 were not documented in the sources read (one search snippet mentioned a small A-site wall fix in May 2026, source not verified).

## 4. Open datasets: licence, size, CS2 versus CS:GO, map coverage, validity for current layouts

### Takeaway
There is no open CS2 dataset with event-level data for both Ancient and Anubis that fits this use: ESTA is CC BY-SA but CS:GO-only (2021 to 2022, 132 Ancient demos, no Anubis); PureSkill.gg's CSDS is CS2, current and at matchmaking/FACEIT level but non-commercial share-alike and gated through AWS Data Exchange; the newer Hugging Face CS2 sets target behaviour cloning, cheat detection or video. The team's own 146 demos remain the best-fitting source.

### Cited Findings

Catalogue (open datasets)

| Dataset | Game and period | Size | Maps | Format | Licence | Notes |
|---|---|---|---|---|---|---|
| ESTA (Xenopoulos and Silva) | CS:GO; online Jan 2021 to May 2022, LAN Jul 2021 to May 2022 | 1,558 demos (878 online, 680 LAN), 41,782 rounds, 8.6M actions, 7.9M frames; 3.9 GB compressed; 25 to 75 MB per demo decompressed | Dust2 197, Mirage 278, Inferno 289, Nuke 260, Overpass 181, Vertigo 169, Ancient 132, Train 52; no Anubis | xz-compressed JSON per demo; frames at 2 per second | CC BY-SA 4.0 | Only readable with awpy 1.x (`awpy==1.3.1`); authors warn it is non-exhaustive — [GitHub](https://github.com/pnxenopoulos/esta), [paper](https://ar5iv.labs.arxiv.org/html/2209.09861) |
| PureSkill.gg CSDS (Competitive CS2 Gameplay) | CS2 (earlier CS:GO); revisions referenced through 3 Aug 2026 | Not stated on the page | Not stated | Per match a "csds" collection of up to 55 channel files plus JSON index (newer revisions one zip per match); channels include `smoke_voxel`, `player_subtick_input`, `round_facts`, `player_round_stats` | CC BY-NC-SA 4.0 plus AWS Data Subscriber Agreement; attribution text "Data provided by PureSkill.gg" | Matchmaking, FACEIT and other third-party matches; free via AWS Data Exchange after approval (a few days), AWS transfer fees apply — [PureSkill docs](https://docs.pureskill.gg/datascience/adx/cs2/csds/), [AWS listing](https://aws.amazon.com/marketplace/pp/prodview-v3o7zrt6okwmo) |
| CQ-Avatar Training (Unit293) | CS2 and CS:GO pro demos from HLTV; citation year 2025 | 2,030,581 sequences, about 37 to 40 GB Parquet | Not listed (Mirage named as example) | 512-tick sequences at 64 Hz with 41 features per tick; parsed with demoparser2 | CC BY 4.0 on the card, which also lists commercial use without permission as out of scope (internally inconsistent) | Built for behaviour cloning, not statistics — [Hugging Face](https://huggingface.co/datasets/Unit293/CQ-Avatar-Training) |
| CS2CD (AntiCheatPT) | CS2 | 48.9 GB | Not checked | Demo-derived cheat-detection data | Not checked | Purpose is cheat detection — [paper](https://arxiv.org/html/2508.06348v1), [dataset card](https://huggingface.co/datasets/adhitsamonkar/CS2CD.Counter-Strike_2_Cheat_Detection/blob/main/README.md) |
| X-Ego-CS | CS2 | 124 hours of footage from 45 professional-level matches | Not checked | First-person video rendered from demos | Not checked | Video representation learning — [arXiv 2510.19150](https://arxiv.org/pdf/2510.19150) |
| OpenCS2, RekaCS2-10k, CounterStrike-1K | CS2 | Not checked | Not checked | POV video with partial tick data | Not checked | World-model and video datasets, not tactical statistics — [OpenCS2](https://huggingface.co/datasets/mikusama99/OpenCS2), [Reka](https://reka.ai/news/cs2-10k-a-large-scale-egocentric-counter-strike-2-dataset), [NeurIPS 2026 poster](https://neurips.cc/virtual/2026/poster/139606) |
| Kaggle `csgo-matchmaking-damage` | CS:GO matchmaking | A blog analysis using it reports 75,844 observations for Mirage | Blog used Mirage only | CSV | Not checked | Source for the DBSCAN smoke study in key question 6 — [Kyran Star blog](https://kyranstar.github.io/csgo.github.io) |

Other facts

- PureSkill's dataset is distributed through AWS Data Exchange and AWS Marketplace; I found no listing on the AWS Open Data Registry — [PureSkill docs](https://docs.pureskill.gg/datascience/adx/cs2/csds/), [AWS listing](https://aws.amazon.com/marketplace/pp/prodview-v3o7zrt6okwmo)
- ESTA's benchmark task is round win probability from game state; an MLP had the lowest log loss on all seven benchmark maps and Train was excluded for small sample (52 demos) — [ESTA paper](https://ar5iv.labs.arxiv.org/html/2209.09861)

### Inferences
- CS:GO-era data should not feed current map facts: ESTA has no Anubis at all, and its Ancient demos predate CS2 and the layout and rules of 2025 to 2026. It remains useful for method validation (does a clustering or win-rate pipeline behave sensibly at 132 demos per map) because its size is close to the team's corpus.
- PureSkill CSDS is the only external set that matches the team's skill level (matchmaking/FACEIT) and is still updated, but CC BY-NC-SA share-alike would attach to derived statistics published in a public repository, and access needs AWS approval. Record it as a candidate for private benchmarking, pending the legal researcher's view.
- ESTA's CC BY-SA 4.0 is also share-alike; publishing derived tables would carry that licence.

### Gaps
- Per-map match counts, date range and skill distribution of PureSkill CSDS (on its Datasheet page, not read).
- Licences and map coverage of CS2CD, X-Ego-CS, OpenCS2, RekaCS2-10k and CounterStrike-1K were not checked because their purpose (video, cheat detection) is off-target.
- I did not collect a source documenting what changed between CS:GO and CS2 for Ancient (geometry, MR12, smoke behaviour); the statement that CS:GO-era numbers are invalid for current layouts is a judgement, not a cited fact.
- No Kaggle CS2 dataset with event-level Ancient or Anubis data was found in one search; absence is not confirmed.

## 5. Tooling: parsers, map data, nav meshes, place names, radar transforms

### Takeaway
The team's current parser, demoparser2 (MIT), already exposes everything needed, including the engine's own per-player place name (`last_place_name`) and grenade trajectories. awpy is now at 3.3.1 (22 Nov 2026, MIT, Rust core) and is the easiest source of versioned map assets (radar images, world-to-radar transform, `.nav` meshes, collision meshes for line-of-sight) through `awpy get`, but its nav API does not expose place names.

### Cited Findings

Catalogue (tooling)

| Tool | Version / status | Licence | What it gives | Notes |
|---|---|---|---|---|
| demoparser2 (LaihoE/demoparser) | 582 commits, 749 stars; Python 3.8+, Node and WASM builds | MIT | `parse_ticks(props)`, `parse_event(s)`, `parse_grenades`, `parse_player_info`, `parse_header`, `list_game_events`; props include `X/Y/Z`, `pitch/yaw`, `is_alive`, `balance`, `current_equip_value`, `round_start_equip_value`, and `last_place_name` (maps to `m_szLastPlaceName`) | `parse_grenades` returns `X, Y, Z, tick, thrower_steamid, grenade_type, entity_id` (fires appear as `CInferno`); `parse_event("bomb_planted")` returns `site`, `tick`, `user_name`, `user_steamid`; the `player=[...]` argument adds `user_`-prefixed props such as `user_X` to events — [README](https://github.com/LaihoE/demoparser), [Python docs](https://raw.githubusercontent.com/LaihoE/demoparser/main/documentation/python/README.md) |
| awpy | 3.3.1 released 22 Nov 2026; Python 3.11+; Polars 2.x; Rust core via PyO3 | MIT | Demo tables (kills, damages, shots, bomb, grenades, smokes, fires, rounds, ticks), stats (KAST, ADR, trades, clutches, utility), plotting on radar images, nav meshes, visibility, map control, round win-probability model with WPA; CLI `awpy info`, `awpy stats`, `awpy get`, `awpy models get` | 643 stars; the README describes a Rust parser core shared with a Deadlock parser, so awpy 3 no longer wraps demoparser2 — [PyPI](https://pypi.org/project/awpy/), [GitHub](https://github.com/pnxenopoulos/awpy), [docs](https://awpy.readthedocs.io/en/stable/) |
| awpy-data assets | Versioned GitHub releases cached under `$HOME/.awpy/<version>/` (override with `AWPY_DATA_DIR`) | Not stated on the docs page | `radars/<map>.png` (plus `_lower` for multi-level maps), `map_data.json` (world-to-radar transform with `pos_x` and `scale`), `navs/<map>.nav`, `geometry/<map>.mesh`, `manifest.json` with checksums | CLI: `awpy get [version]`, `awpy versions`, `awpy maps`, `awpy clear` — [awpy visibility and map data](https://awpy.readthedocs.io/en/stable/visibility.html) |
| awpy `NavMesh` | CS2 nav format version 36 | MIT | `NavMesh("de_dust2")` or a `.nav` path; `areas` DataFrame (`area_id`, centroid, `size`, `n_connections`), `find_area(point)`, `neighbors`, `find_path(start, end, weight="distance"|"hops"|"size")` | No place names or callouts on areas — [awpy nav docs](https://awpy.readthedocs.io/en/stable/nav.html) |
| awpy `VisibilityChecker` | Current | MIT | Loads the map collision mesh, builds a BVH, `is_visible(a, b)` for a straight segment | Static geometry only: no smokes, doors or penetration; positions are not eye positions — [awpy visibility docs](https://awpy.readthedocs.io/en/stable/visibility.html) |
| cs2-nav (JanEricNitschke/cs2_meeting_points) | 712 commits; `pip install cs2-nav` | MIT | Rust navigation and visibility utilities for awpy; computes where T and CT can first see each other from spawn ("meeting points", spread timings) on a 200x200 walkability grid, with a nightly job that regenerates changed maps | Site references Mirage, Ancient, Dust2, Train, Nuke; Anubis not confirmed — [GitHub](https://github.com/JanEricNitschke/cs2_meeting_points), [project site](https://janericnitschke.github.io/cs2_meeting_points) |
| demoinfocs-golang | v6 import path; 1.1k stars | MIT | Go parser for CS2 and CS:GO (and live CSTV+ broadcasts); `GameState.GrenadeProjectiles`; examples for heatmaps and nade trajectories; README benchmark about 0.89 s per demo | — [GitHub](https://github.com/markus-wa/demoinfocs-golang) |
| cs-demo-analyzer (`csda`, engine of CS Demo Manager) | 240 commits | MIT | CLI export to `csv`, `json` or `csdm`; `-positions` adds player and grenade positions; `-source` handles valve, faceit, esl, esea, 5eplay and others; time-to-kill and time-to-damage need map collision geometry | — [GitHub](https://github.com/akiver/cs-demo-analyzer) |

Other facts

- In CS2, place names shown on the HUD are set by `env_cs_place` mesh entities in the map (oriented bounding boxes with a `place_name` key that is localised in game), rather than by nav-mesh places as in CS:GO — [Valve developer wiki: env_cs_place](https://developer.valvesoftware.com/wiki/Env_cs_place) (snippet only; page returned 403), [CS:GO places for a navigation mesh](https://developer.valvesoftware.com/wiki/Counter-Strike:_Global_Offensive/Places_for_a_Navigation_Mesh)
- awpy's documentation exists in two generations: older "latest" pages describe `awpy get navs`, `awpy get maps` and `awpy get tris` with JSON navs and `.tri` files, while the current stable pages describe a single `awpy get` asset cache with `.nav` and `.mesh` files — [older nav example](https://awpy.readthedocs.io/en/latest/examples/nav.html), [stable visibility page](https://awpy.readthedocs.io/en/stable/visibility.html)
- ESTA files are only compatible with awpy 1.x, not 2.x or later — [ESTA README](https://github.com/pnxenopoulos/esta)
- The cs2_meeting_points author rejected standard nav meshes for timing work because their paths can be suboptimal and incomplete and missed some fast routes — [project site](https://janericnitschke.github.io/cs2_meeting_points)

### Inferences
- The brief's "awpy 2.x" is out of date: the current line is 3.x with a different CLI and its own Rust parser. Pin the awpy and awpy-data versions if they are used, and cite the awpy-data release tag as the provenance of map assets.
- Official callout names can be obtained without any third-party site by sampling `last_place_name` per player tick with demoparser2. Aggregating (x, y, z) to place name across the team's own demos gives an empirical map of Valve's place volumes, which can be compared with the team's hand-drawn zone polygons.
- awpy-data is the lowest-effort way to get current Ancient and Anubis radar images, transforms, nav and collision meshes that track game updates; the alternative is extracting them from the game's VPK files.
- Line-of-sight plus nav distance (awpy or cs2-nav) allows timing facts ("earliest possible contact at X") to be computed rather than quoted, though cs2-nav's Anubis coverage needs checking.

### Gaps
- Whether awpy 3 itself surfaces a place-name column was not confirmed (the nav page does not; the datasets reference page was not read).
- awpy-data's licence, its release cadence after map updates, and whether it has a post-21-Jan-2026 Anubis were not checked.
- How awpy-data extracts assets from the game (tool chain) was not on the pages read.
- `map_data.json` keys beyond `pos_x` and `scale` (for example `pos_y`, level splits) were not visible in the page summary.
- clarity (Java) and other parsers were not examined.
- demoparser2's latest release number and date were not visible on the repository page.

## 6. Mining methods with evidence: turning demos into knowledge-base content

### Takeaway
Published work supports a simple pipeline: density-cluster grenade landing points (optionally with throw position and view angle) to discover standard utility, name clusters by landing zone, and attach round-outcome statistics. Evidence comes from one CS:GO blog study (DBSCAN on Mirage smokes), two live demo-mining products with explicit grouping rules, and academic work on win probability, navigation-mesh distance and strategy clustering. Published sample sizes range from 2 demos (lineup discovery) to 4,682 matches (win-probability models); no source gives a formal minimum sample for zone-level statistics.

### Cited Findings

Grenade clustering and lineup discovery

- A CS:GO blog study clustered smoke landing positions on Mirage with DBSCAN (dense areas become clusters, sparse throws become outliers labelled -1), then ran logistic regression of round winner on per-cluster grenade counts by side and type, including interaction terms for smoke combinations; it used matchmaking data from a Kaggle dataset (75,844 observations) and does not report `eps` or `min_samples` — [Kyran Star](https://kyranstar.github.io/csgo.github.io)
- The same study's own limitations: non-professional data, associations not causation, high variance in the outlier group, one map only, and group-level smoke interactions showed no significant increase in T win chance — [Kyran Star](https://kyranstar.github.io/csgo.github.io)
- SteamAnalyst groups throws by release spot, view angle and landing place and shows a lineup after it has been seen twice; with that rule it lists 553 lineups from 9 Ancient demos and 96 from 2 Anubis demos, and records throw type (standing, running, jumping, which click) — [SteamAnalyst Ancient](https://www.steamanalyst.com/lineups/ancient), [SteamAnalyst Anubis](https://www.steamanalyst.com/lineups/anubis)
- cs2-meta-engine buckets throws by throw position (75 units), then by stand position and angle (6 degrees); labels technique from velocity, stance, buttons and throw strength; ranks lineups by `round_win_rate x log1p(throws) x (1 + avg_utility_damage/100)`; and reports recurring cores of 3 to 4 grenades thrown within 10 seconds as executes with win rates — [cs2-meta-engine](https://github.com/Twoos123/cs2-meta-engine)
- HDBSCAN runs DBSCAN over varying epsilon and keeps the most stable clustering; its main parameter is minimum cluster size — [scikit-learn-contrib/hdbscan](https://github.com/scikit-learn-contrib/hdbscan)
- demoinfocs-golang ships a grenade-trajectory example and a heatmap example; UtilityMapper generates heatmaps of utility usage from grenade coordinates — [demoinfocs-golang](https://github.com/markus-wa/demoinfocs-golang), [UtilityMapper](https://github.com/Uberibsen/UtilityMapper)

Win probability, location and economy

- "Valuing Player Actions in Counter-Strike" used 4,682 LAN matches with public demos from HLTV (over 70 million events; training Oct 2016 to May 2019, test Jun to Dec 2019) to train a round win-probability model; XGBoost was best (log loss 0.5353, Brier 0.1842, AUC 0.7913) with features map, time, equipment value, players and HP remaining, bomb planted and site, and team distance to bombsites — [Xenopoulos et al. 2020](https://ar5iv.labs.arxiv.org/html/2011.01324)
- The same paper measures location with graph distance over the navigation mesh (A* over nav areas) and argues it handles obstructions and vertical levels better than Euclidean distance — [Xenopoulos et al. 2020](https://ar5iv.labs.arxiv.org/html/2011.01324)
- "Optimal Team Economic Decisions in Counter-Strike" builds a game-level win-probability model from scores, equipment, money and spending, reports a pattern of sub-optimal team spending and defines an Optimal Spending Error metric — [Xenopoulos, Coelho, Silva 2021](https://arxiv.org/abs/2109.12990)
- ESTA's benchmark trains win-probability models per map on 1,558 demos (132 to 289 per map) and drops Train at 52 demos as too small — [ESTA paper](https://ar5iv.labs.arxiv.org/html/2209.09861)
- awpy ships a round win-probability model and player win-probability-added attribution, plus stats for KAST, ADR, trades, clutches and utility — [awpy on PyPI](https://pypi.org/project/awpy/), [awpy GitHub](https://github.com/pnxenopoulos/awpy)

Strategy, execute and timing discovery

- ggViz tokenises game states by where players are (spatial tokens) and retrieves similar situations from over 10 million game states in seconds through a sketch query; accepted at CHI Play 2022 — [ggViz](https://arxiv.org/abs/2107.06495)
- Bayes Esports clustered player paths from thousands of rounds into roughly seven to ten path clusters per role and encoded each round's strategy as a short code (one number per player path plus the bomb), reporting that 80% of Dust2 rounds are described by 160 strategies — [Esports Insider](https://esportsinsider.com/?p=66790) (snippet only; page returned 403)
- An academic study applied DBSCAN to pre-processed player metrics over 10,500 pistol rounds from ESTA to cluster player behaviour — [IPSJ record](https://ipsj.ixsq.nii.ac.jp/records/232893/export/json) (snippet only)
- cs2_meeting_points computes earliest T/CT contact points per map from spawn positions by expanding reachable grid tiles over time and testing line of sight between newly reached tiles, producing timed spread frames; built so timings need not be re-checked by hand after each map update — [project site](https://janericnitschke.github.io/cs2_meeting_points)

Plant and site statistics

- Plant-site share is published at community level (Ancient 40.9% A / 59.1% B, Anubis 46.1% A / 53.9% B, FACEIT "Season 8 Matchmaking data") but without sample size or period — [skin.club news](https://community.skin.club/en/news/in-cs2-matchmaking-the-bomb-is-more-often-planted-on-a)
- demoparser2's `bomb_planted` event carries the site and can be enriched with the planter's coordinates and place name through the `player` argument — [demoparser2 Python docs](https://raw.githubusercontent.com/LaihoE/demoparser/main/documentation/python/README.md), [demoparser2 README](https://github.com/LaihoE/demoparser)

### Inferences
- Suggested recipe per map and grenade type, assembled from the sources above: take detonation points (smoke detonate, inferno start, flash and HE detonate), cluster on landing (x, y, z) with HDBSCAN or DBSCAN, sub-cluster each landing cluster on throw position and view angle (cs2-meta-engine's 75 units and 6 degrees are a documented starting point), require minimum support (SteamAnalyst uses 2 sightings; use a higher bar plus "seen in at least k distinct matches" for a "standard" label), and name each cluster by landing zone from the team's polygons or `last_place_name`.
- Sample size reasoning (my arithmetic, normal approximation, 95% interval at p = 0.5): n = 30 gives about plus or minus 18 points, n = 100 about plus or minus 10, n = 400 about plus or minus 5, n = 1,500 about plus or minus 2.5. Assuming roughly 20 to 22 rounds per CS2 demo and about 73 demos per map, the team has roughly 1,500 rounds per map: enough for map-level and site-level rates (side win rate, site hit share, plant share), marginal for per-zone opening-duel win rates (about 1,500 opening duels spread over 15 to 20 zones gives about 75 to 100 per zone, so plus or minus 10 points), and too thin for per-lineup round-win effects.
- Lineup discovery needs far less data than outcome statistics: SteamAnalyst finds hundreds of repeated throws from under ten demos, so 70 or so demos per map should saturate the common smokes at matchmaking/FACEIT level. Frequency ("thrown in x% of T rounds, n = ...") is a safer card than win-rate effect, which the Mirage study found weak and confounded even at tens of thousands of observations.
- Outcome-linked statistics should be published as descriptive rates with n and interval, not as causal advice: both the Mirage study and the WPA paper show that equipment value and players alive dominate round outcome, so raw "win rate when smoke X is thrown" is confounded by buy type. Stratifying by buy type (pistol, eco, full buy) is the minimum control.
- Post-plant position success, rotation timing and trade rates per zone have no published CS2 method found in this pass; they can be built from the same primitives (bomb_planted tick and position, player positions sampled per tick, kill events with a trade window, nav distance), but the definitions will be the team's own and should be documented with the statistic.
- For Anubis, compute every positional statistic separately for demos before and after 21 Jan 2026.

### Gaps
- No peer-reviewed paper was found that clusters grenade landings to discover lineups in CS2 or CS:GO; the evidence is one blog and two products.
- No source states a required sample size for stable zone-level statistics; the figures above are my own binomial arithmetic. A csdb.gg search snippet said forty pistol rounds give a margin of error near eight points (which matches one standard error), but I could not locate the page.
- The trade-window definition used by awpy 3 (seconds) and by Leetify or HLTV was not retrieved.
- No published study was found for plant-spot (within-site) win rates, opening-duel maps per zone, rotation timing or post-plant positions in CS2. A Leiden master's thesis on CS2 playstyle with a utility-usage section exists ([LIACS thesis](https://theses.liacs.nl/pdf/2025-2026-OtteJJacob.pdf)) but was not read.
- Leetify, PureSkill.gg, Refrag and scope.gg engineering blog posts describing their own aggregation methods were not found in the searches run.
- The Bayes Esports and IPSJ items are snippet-only and should be checked before being cited in the final report.
- The round count per demo and the even split of the 146 demos between the two maps are assumptions, not measured values.

## 7. Turning statistics into retrievable knowledge: data cards versus a queryable table

### Takeaway
The literature and practitioner reports found point to a hybrid: keep numbers in a structured store queried by exact lookup (SQL or a typed tool), and use natural-language text only for descriptions, definitions and the context that helps retrieval. Flattening tables into embedded text loses structure and embeds numbers poorly, while free-form text-to-SQL fails silently on anything beyond simple lookups.

### Cited Findings
- A controlled table-QA study built paired structured and semi-structured versions of the same content and found SQL-based methods are highly accurate on structured input but degrade on semi-structured data, LLM reading is flexible but less precise, hybrids balance the two especially with noisy schemas, effects grow with table size and query complexity, and no single method wins everywhere — [Same Content, Different Representations (arXiv 2509.22983)](https://arxiv.org/abs/2509.22983)
- The same study reportedly found that verbalising only the query-relevant columns gave the best accuracy while verbalising all columns gave no gain — [arXiv 2509.22983 full text](https://arxiv.org/pdf/2509.22983) (snippet only)
- The TableRAG paper argues that the common practice of flattening tables and chunking them disrupts tabular structure, loses information and weakens multi-hop reasoning, and combines SQL execution with text retrieval instead — [TableRAG (arXiv 2506.10380)](https://arxiv.org/html/2506.10380v2) (snippet only)
- A patent on RAG for structured tabular data notes that numerical values lack the semantic features embedding models rely on, complicating retrieval — [US patent 12524412](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12524412) (snippet only)
- A practitioner pilot of RAG-based text-to-SQL reports the main failure modes: retrieval surfacing only some of the needed tables, medium-complexity aggregations that run but return wrong results ("the most dangerous mode because nothing flags it"), confusion between similarly named columns, and no recovery in single-pass generation — [HackerNoon, chunking strategies for structured data, part 2](https://hackernoon.com/chunking-strategies-for-structured-data-in-rag-systems-part-2-where-text-to-sql-falls-short)
- The same article recommends matching the index to the query pattern (row-level chunks for point lookups, the SQL engine for analytical questions), indexing per table the DDL, three to five sample rows in natural language, plain-language column descriptions and join keys, and curating 15 to 20 or more question-to-SQL examples — [HackerNoon](https://hackernoon.com/chunking-strategies-for-structured-data-in-rag-systems-part-2-where-text-to-sql-falls-short)

### Inferences
- For this project the two options are complementary rather than alternatives. Pattern A, data cards: one templated sentence or short paragraph per pre-computed aggregate, generated by code, carrying the statistic's ID, n, date range, skill level, map version and definition, embedded for retrieval. Pattern B, statistics tool: a fixed set of parameterised queries over the same table (for example `site_hit_share(map, side, buy_type)`), returning rows with the same IDs. Cards make statistics discoverable from a vague question; the tool makes the number exact. Both point at one table, so the verifier checks a single source of truth.
- Pre-computed aggregates with fixed, typed query functions avoid the silent text-to-SQL failures described above, which matters more with a 14B local model than with a large hosted one. Free-form SQL generation is not needed if the question space is a known list of statistics.
- Each card should verbalise only the columns relevant to its question (per the table-QA finding) and keep the number in a structured field alongside the text, so the model cites the field rather than re-reading digits from prose.
- Suggested card fields (my proposal): `stat_id`, `map`, `map_version` (for Anubis: pre or post 21 Jan 2026), `side`, `zone` or `cluster_id`, `metric`, `value`, `n`, `interval`, `date_from`, `date_to`, `skill_tier`, `source` (own corpus or pro reference), `definition_id`, `generator_commit`. A suppression rule (no card below a minimum n) is the cheapest guard against the model quoting noise.
- Lineup cards are a special case where the "number" is a coordinate set; storing the `setpos`/`setang` line and landing zone as structured fields with a templated description mirrors what SteamAnalyst and Valve's annotations already do.

### Gaps
- No source specific to sports or esports coaching RAG with numeric facts was found; the recommendations above are transferred from general table-QA and enterprise text-to-SQL work.
- Several items in this section are preprints, a patent and a blog; only the arXiv abstract and the HackerNoon article were read in full.
- No evidence was gathered on how small local models (Qwen3-14B class) handle tool calls for statistics versus reading numbers from retrieved text; this needs the team's own evaluation.
- "Data card" as a named pattern with published evaluation was not found; the term is used here descriptively.

## 8. Text and video acquisition tooling (technical side only)

### Takeaway
The technical route is settled and local: Liquipedia through its MediaWiki API (rate-limited, with an identifying User-Agent), trafilatura for article extraction, yt-dlp or youtube-transcript-api for captions from a residential connection, and faster-whisper or WhisperX on the local GPU with a CS vocabulary hint for videos without usable captions. No benchmark of speech-to-text on Counter-Strike commentary was found, so quality must be measured on a small sample.

### Cited Findings
- Liquipedia MediaWiki API rules: at most one request per two seconds, `action=parse` at most one per 30 seconds, custom User-Agent with project and contact details (generic agents such as "Python-requests" are likely blocked), gzip support, connection reuse, one IP; automated access to rendered HTML is not permitted; content is CC BY-SA 3.0 with attribution — [Liquipedia API terms](https://liquipedia.net/api-terms-of-use)
- trafilatura combines XPath rules with a readability-style fallback; its own evaluation page (small internal sample) reports a combined F-score of about 0.90 for trafilatura 1.2.2 (fast) against about 0.80 for readability-lxml — [trafilatura evaluation](https://trafilatura.readthedocs.io/en/latest/evaluation.html)
- A 2026 benchmark preprint (WCXB) finds top extractors perform similarly on article pages but diverge sharply on structured page types (F1 0.41 to 0.84) — [arXiv 2605.21097](https://arxiv.org/html/2605.21097v1)
- A third-party write-up of that benchmark reports trafilatura at F1 0.791 over 1,497 pages and 0.585 on forum pages — [dev.to](https://dev.to/murroughfoley/rs-trafilatura-page-type-aware-web-content-extraction-in-rust-2ppf) (secondary source)
- An independent 2023 comparison concludes Readability, trafilatura and DOM Distiller are the most robust extractors — [Bevendorff et al. slides](https://webis.de/downloads/publications/slides/bevendorff_2023b.pdf)
- youtube-transcript-api works from home connections but is commonly blocked (`RequestBlocked`, `IpBlocked`) on cloud server IPs; issue threads in 2026 still report this on AWS — [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api), [issue 593](https://github.com/jdepoix/youtube-transcript-api/issues/593)
- A 2026 developer write-up attributes empty transcripts to missing PoToken plus datacentre-IP blocking and notes yt-dlp can be affected by cloud IP blocking too — [dev.to](https://dev.to/jamhimself/why-your-youtube-transcript-scraper-started-returning-empty-strings-and-how-to-fix-it-in-2026-20ed)
- faster-whisper exposes `hotwords` (hint phrases that bias decoding towards specific vocabulary such as technical terms and jargon) in addition to `initial_prompt` — [faster-whisper advanced features (DeepWiki)](https://deepwiki.com/SYSTRAN/faster-whisper/8.2-advanced-features)
- Whisper's `initial_prompt` applies only to the first window of audio — [openai/whisper pull request 2070](https://github.com/openai/whisper/pull/2070)
- A course-assistant study found a prompt listing key terms substantially improved recognition of domain vocabulary — [arXiv 2603.04657](https://arxiv.org/pdf/2603.04657)
- The closest analogue to esports casting found is an evaluation of prompt generation for Whisper on 421 NBA commentary segments, a domain "characterized by dense proper nouns and technical terminology"; the work also notes prompts can introduce words not present in the audio — [arXiv 2602.18966](https://arxiv.org/html/2602.18966)
- WhisperX builds on faster-whisper with batched inference and adds word-level alignment and speaker diarisation; faster-whisper alone is lighter when timestamps per word and speakers are not needed — [WhisperX skill description](https://www.skillsdirectory.com/skills/theplasmak-whisperx) (weak secondary source)

### Inferences
- Run caption and video fetching from the owner's Windows machine (residential IP), not from the cloud API host, to avoid the datacentre blocks reported for both caption tools.
- For CS content, prefer `hotwords` (applied throughout) over `initial_prompt` alone (first window only) and seed it with callout names taken from the engine's place names and the team's zone list for Ancient and Anubis, plus weapon and utility terms; then spot-check a sample, because prompts can inject terms that were not spoken.
- WhisperX's word-level timestamps are useful if transcript chunks should link back to a video time; plain faster-whisper is enough for text-only cards.
- trafilatura is adequate for guide articles; forum-like and heavily structured pages (lineup grids, stats tables) extract poorly and are better handled by an API or skipped.
- Transcripts are a route to text cards, not to numbers: any figure spoken in a video would still fail the "verifiable source" rule unless matched to a statistic the team computed.

### Gaps
- No measurement of Whisper-family accuracy on CS2 commentary or coaching videos was found; a small hand-checked benchmark is needed.
- yt-dlp's current subtitle options and behaviour were not verified against its documentation in this pass.
- Sitemap crawling tools and MediaWiki export specifics (`action=query&prop=revisions`, `Special:Export`) were not looked up; only Liquipedia's rules were read.
- Whether each site's terms allow fetching and storing its text or transcripts is for the legal researcher.
