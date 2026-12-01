# Licensing and reuse: rights map for a CS2 tactics retrieval knowledge base (Poland/EU, checked 30 November 2026)

Research notes, not legal advice. Site terms, robots.txt files and case status were checked on 30 November 2026 and can change. Legend: **[settled]** = clear from statute, licence text or CJEU case law; **[uncertain]** = contested, pending or untested. "(nv)" = cited from the official text as known to the researcher, page not re-opened in this session. "(extract)" = the page blocked automated reading (bot wall); wording comes from a search-engine extract of that page. Terms of use are paraphrased, not quoted; statutes and CC legal code (public domain) are quoted briefly.

## 1. Liquipedia: licence of text, images and data; API terms; attribution; share-alike when mixed with own CC BY 4.0 notes, in fine-tuning data and in retrieved passages

### Takeaway
Liquipedia text is CC BY-SA 3.0 and may be stored, redistributed in the public repo and shown to users, provided each passage carries attribution and the licence notice and any adaptation of it stays under BY-SA (3.0 or later); images, logos and other files are not covered and should not be copied. Keeping unmodified Liquipedia passages as separate, labelled items next to own CC BY 4.0 notes is a "collection" and does not infect the own notes; merging or rewriting Liquipedia wording into a note makes that note an adaptation that must be BY-SA.

### Cited Findings
- [settled] Liquipedia's API terms state that content is under CC BY-SA 3.0 and that re-users must attribute Liquipedia as the source of the data — [Liquipedia API Terms of Use](https://liquipedia.net/api-terms-of-use)
- [settled] The copyrights policy says all text content is licensed CC-BY-SA 3.0; images and media are not automatically under that licence, many were supplied under separate terms that may be incompatible, and each file's description page must be checked — [Liquipedia:Copyrights](https://liquipedia.net/tft/Liquipedia:Copyrights) (extract)
- Liquipedia's reuse help page: attribution is required for text, images and screenshots taken from the wiki; wording is flexible but must at least say the content is from Liquipedia and link to Liquipedia or the article; derivative works must be under the same CC-BY-SA 3.0 or a compatible licence — [Help:Reusing and remixing Liquipedia content](https://liquipedia.net/starcraft/Help:Reusing_and_remixing_Liquipedia_content) (extract)
- API rate limits: MediaWiki API no more than 1 request per 2 seconds; `action=parse` no more than 1 request per 30 seconds; LPDB API within the plan's limit — [Liquipedia API Terms of Use](https://liquipedia.net/api-terms-of-use)
- API conduct rules: a custom User-Agent naming the project with contact details is required (generic agents such as python-requests are likely to be blocked); the client must accept gzip; results must be cached and reused as long as possible; only one IP address at a time; violations lead to automated temporary IP bans that can become permanent — [Liquipedia API Terms of Use](https://liquipedia.net/api-terms-of-use)
- Automated access to non-API endpoints (generated HTML pages) is not permitted; using the MediaWiki API for non-editing purposes is described as not supported, with data users pointed to the LPDB API — [Liquipedia API Terms of Use](https://liquipedia.net/api-terms-of-use)
- LiquipediaDB (LPDB) API access is granted only on an approved request, with a private key that must not be shared; the terms page states no pricing, tiers or educational exemption, and does not mention AI or machine learning — [Liquipedia API Terms of Use](https://liquipedia.net/api-terms-of-use)
- robots.txt (fetched 30 Nov 2026) disallows the whole site for named crawlers including GPTBot, ClaudeBot, Claude-Web, cohere-ai, meta-externalagent, Amazonbot, ChatGPT-User and YouBot; the `User-agent: *` group only disallows specific paths. No `/ai.txt` and no `/.well-known/tdmrep.json` exist (both 404) — [liquipedia.net/robots.txt](https://liquipedia.net/robots.txt)
- CC BY-SA 3.0 Unported defines a Collection as one "in which the Work is included in its entirety in unmodified form along with one or more other contributions", and says a Collection "will not be considered an Adaptation" — [CC BY-SA 3.0 legal code, s.1(a)-(b)](https://creativecommons.org/licenses/by-sa/3.0/legalcode)
- Section 4(a) says the licence "does not require the Collection apart from the Work itself to be made subject to the terms of this License" — [CC BY-SA 3.0 legal code, s.4(a)](https://creativecommons.org/licenses/by-sa/3.0/legalcode)
- Section 4(b): an Adaptation may be distributed only under (i) this licence, (ii) "a later version of this License with the same License Elements", (iii) a CC jurisdiction licence with the same elements, or (iv) a Creative Commons Compatible License (item iv nv) — [CC BY-SA 3.0 legal code, s.4(b)](https://creativecommons.org/licenses/by-sa/3.0/legalcode)
- Section 4(c): credit must be "reasonable to the medium or means You are utilizing" and "may be implemented in any reasonable manner"; pre-4.0 licences also require the title of the work — [CC BY-SA 3.0 legal code, s.4(c)](https://creativecommons.org/licenses/by-sa/3.0/legalcode); [CC FAQ](https://creativecommons.org/faq/)
- CC FAQ: a licence can be chosen for a collection, but this does not change the licence of the included material; an unaltered excerpt used to illustrate a point is usually not an adaptation; ShareAlike applies to the modified work, not to a collection that merely contains it (CC's example: a BY collection whose BY-SA photos keep their own licence) — [CC FAQ](https://creativecommons.org/faq/)
- CC BY-SA 3.0 Unported contains no clause on sui generis database rights; only the 4.0 licences license those rights on the same conditions as copyright — [CC BY-SA 3.0 legal code](https://creativecommons.org/licenses/by-sa/3.0/legalcode); [CC FAQ](https://creativecommons.org/faq/)
- [uncertain] CC's AI guidance (conservative reading): for RAG, attribution tied to the particular output with a link to the source is ideal; for training, a link to the source of the dataset could suffice; if models or outputs are based on ShareAlike content and shared publicly, following SA would mean using the same CC licence; CC itself warns this is likely over-compliance — [Using CC-licensed works for AI training](https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/)
- CC licences apply only where copyright permission is needed; a use covered by an exception or limitation does not need to follow the licence terms — [CC FAQ](https://creativecommons.org/faq/); [CC legal primer, 15 May 2025](https://creativecommons.org/2025/05/15/understanding-cc-licenses-and-ai-training-a-legal-primer/)

### Inferences
- Repository: keep Liquipedia passages verbatim (or with clearly marked trims) in their own files or records with a per-directory licence notice (CC BY-SA 3.0) and per-passage credit; the repo as a whole is then a collection and the own notes stay CC BY 4.0. The root README/LICENSE should say the repo is multi-licensed.
- A note that rewrites, translates (for example into Polish) or merges Liquipedia wording is an adaptation and must be released as CC BY-SA 3.0 or CC BY-SA 4.0, not CC BY 4.0. A note that takes only facts (dates, roster changes, map pool, utility names) in the team's own words is not an adaptation because facts are not protected (see section 9).
- Private index: BY-SA conditions bite on distribution or public performance, not on private copies, so embedding and storing Liquipedia text is fine; the conditions apply when a passage is shown to users or the index is published.
- Display: every retrieved Liquipedia passage shown to a user needs page title, "Liquipedia contributors", link to the page, licence name and link, and a note if trimmed. A workable line: `"<Page title>", Liquipedia Counter-Strike wiki, by Liquipedia contributors, CC BY-SA 3.0, <page URL> (excerpt, retrieved <date>)`.
- [uncertain] Whether an LLM answer that paraphrases a BY-SA passage is itself an "adaptation" that must be BY-SA is untested. Lowest-risk practice: show the passage as a clearly separated, attributed source card and state that answers drawing on BY-SA sources may be reused under BY-SA.
- [uncertain] Fine-tuning: copying for training is licensed by BY-SA anyway (reproduction is permitted); the open question is whether published fine-tuned weights are an adaptation. Conservative route if weights are ever published: keep BY-SA text out of fine-tuning data, or publish a source list with attribution and accept BY-SA-compatible terms for the dataset. A published dataset containing Liquipedia passages must in any case keep those passages under BY-SA with attribution.
- The robots.txt AI-bot block and the API terms govern how content is fetched; they do not withdraw the CC licence on text already lawfully obtained. For "a few sections", manual copy by a person or low-rate MediaWiki API calls with a proper User-Agent is the cleanest route; never scrape HTML.
- Structured data pulled in bulk from Liquipedia (results, rosters) could engage the EU sui generis database right, which CC BY-SA 3.0 Unported does not expressly license; use the LPDB API under its terms for anything beyond prose excerpts.

### Gaps
- The Liquipedia:Copyrights and reuse help pages sit behind a human-verification wall; wording above is from search extracts, not a direct read. The counterstrike-wiki copy of the policy was not read.
- LPDB eligibility, pricing and any AI clause in the LPDB contract are not public on the terms page.
- No source found on who the legal "maker" of the Liquipedia database is or where it is established (matters for the sui generis right).

## 2. Other wikis: Counter-Strike wiki on Fandom and the Valve Developer Community wiki

### Takeaway
Fandom wiki text is CC BY-SA 3.0 Unported and reusable like Liquipedia text, but Fandom's Terms of Use forbid scraping, automated access and AI training without written consent, so content should be taken manually and never crawled. The Valve Developer Community wiki is not Creative Commons; it runs on a site-specific licence tied to Valve game licences, so treat it as paraphrase-and-link only.

### Cited Findings
- [settled] Fandom: text on wikis is under CC BY-SA 3.0 (Unported) unless a wiki states another licence on its edit page; discussions and chat content are not CC-licensed (licensed to Fandom only); non-text media should not be assumed to be under the text licence and each file page must be checked — [Fandom Licensing](https://www.fandom.com/licensing)
- Fandom attribution: contributors agree that a hyperlink or URL to the article, a link to a stable licence-conforming copy, or a list of authors satisfies attribution — [Fandom Licensing](https://www.fandom.com/licensing)
- Fandom Terms of Use prohibit using robots, spiders or scrapers to extract or index content, prohibit any automated access without written permission, prohibit bypassing robot-exclusion measures, and prohibit using or copying content to train a machine learning or AI system without prior written consent; they carve out reuse of wiki text as permitted on the licensing page; California law governs — [Fandom Terms of Use](https://www.fandom.com/terms-of-use)
- counterstrike.fandom.com returned HTTP 403 to a plain automated request for robots.txt, ai.txt and tdmrep.json (bot protection) — [counterstrike.fandom.com/robots.txt](https://counterstrike.fandom.com/robots.txt)
- Valve Developer Community terms: users who post material grant Valve and all users of the site a worldwide, non-exclusive, perpetual, royalty-free licence, subject to the user's existing licence to the Valve game, Source engine or SDK; the terms do not expand those licences — [Valve Developer Community:Terms of Use](https://developer.valvesoftware.com/wiki/Valve_Developer_Community:Terms_of_use) (extract)
- VDC robots.txt disallows only the MediaWiki API and special pages for all agents (no AI-specific rules); the site serves a bot-check page to automated browsers; no ai.txt or tdmrep.json — [developer.valvesoftware.com/robots.txt](https://developer.valvesoftware.com/robots.txt)

### Inferences
- Fandom CS wiki passages can be Tier 1 (verbatim with attribution, BY-SA) if a person copies specific sections; any crawler, bulk export by bot or use for fine-tuning collides with the Terms of Use (a contract risk under California law even though the text licence allows reuse).
- VDC content (console commands, engine behaviour, mapping facts) is mostly factual: write own notes and link. Do not redistribute VDC text in the public repo.

### Gaps
- The VDC copyrights page and full terms could not be opened directly; only a search extract was available, and the licence to "all users of the site" is not clearly a licence to redistribute off-site.
- The CS Fandom wiki's own edit-page licence statement was not checked (Fandom allows per-wiki exceptions).

## 3. Valve: Steam Subscriber Agreement, game content, map names, radar images, screenshots, video policy, Steam Community guides

### Takeaway
Valve licenses game content for personal, non-commercial use and publishes an explicit permission only for videos (non-commercial, ad monetisation allowed, no separate distribution of assets); there is no equivalent written permission for screenshots or radar images. Steam Community guides remain their authors' property with a licence to Valve only, so they are paraphrase-and-link sources.

### Cited Findings
- [settled] Steam Subscriber Agreement (last updated 10 September 2026): content and services are licensed for personal, non-commercial use (s.2.A); copying or reproducing content and exploiting it for any commercial purpose are barred (s.2.G) — [Steam Subscriber Agreement](https://store.steampowered.com/subscriber_agreement/)
- SSA s.4 prohibits scripts, bots and other non-human-controlled automation for interacting with Steam content — [Steam Subscriber Agreement](https://store.steampowered.com/subscriber_agreement/)
- SSA s.6: user-generated content (anything made available to other users through Steam's multi-user features, which covers guides and forum posts) is licensed by the user to Valve on a worldwide, non-exclusive, free basis for the duration of the rights; the section grants no reuse rights to other users or third parties for general UGC (Workshop items are the exception) — [Steam Subscriber Agreement](https://store.steampowered.com/subscriber_agreement/)
- For EU subscribers the SSA is governed by the law of the subscriber's country of habitual residence — [Steam Subscriber Agreement](https://store.steampowered.com/subscriber_agreement/)
- Valve video policy: making and publishing videos that use Valve game content (playthroughs, instructional videos) is encouraged; use must be non-commercial (no charging to view, no selling or licensing the video); monetising through the YouTube partner programme and similar is allowed; taking assets such as voice, music or items and distributing them separately is not allowed; third-party content needs its owner's permission; the policy addresses videos only and says nothing about screenshots or still images — [Valve Video Policy](https://store.steampowered.com/video_policy)
- steamcommunity.com robots.txt disallows only a few action paths (trade, linkfilter, email); no AI-specific signals — [steamcommunity.com/robots.txt](https://steamcommunity.com/robots.txt)

### Inferences
- Map names and callouts ("Ancient", "Anubis", "B site") are names and facts, not works; using them is free under copyright (trade-mark use of "Counter-Strike" should stay descriptive, with a "not affiliated with Valve" note).
- Radar/overview images are Valve game assets. Showing them inside a review tool is widespread and tolerated, but it is not covered by the video policy; committing extracted Valve assets to a public repository is closest to the "distributing assets separately" case the policy excludes, and a commercial product would sit outside the "personal, non-commercial" licence. [uncertain]
- Own gameplay clips recorded from demos fit the video policy while the service is free; charging users to view clips would break the non-commercial condition.
- Steam guides and Steam forum posts: all rights stay with authors; no open licence. Read, extract facts in own words, link; no verbatim storage in the repo.

### Gaps
- No Valve statement found on screenshots, radar images or third-party tools using overview images; no CS2-specific fan-content policy located.
- Whether Valve treats a paid coaching product using radar images and clips as needing a licence is unknown; would need direct contact with Valve.

## 4. Commercial guide sites and media: terms on scraping and reuse, and machine-readable opt-outs (robots.txt, ai.txt, TDMRep, "noai")

### Takeaway
Every commercial site checked reserves all rights and most forbid scraping or automated extraction in their terms; none publishes an open licence, so none may be stored verbatim in the public repo. Machine-readable AI opt-outs are patchy: Leetify blocks named AI crawlers, csnades.gg carries Cloudflare's content-signals notice, and no site had ai.txt, TDMRep or "noai" tags.

### Cited Findings
Checks run on 30 November 2026 (plain HTTP requests for `/robots.txt`, `/ai.txt`, `/.well-known/tdmrep.json`; homepage or blog index scanned for robots/TDM meta tags and headers).

| Site | Terms on reuse and scraping | robots.txt and AI signals |
|---|---|---|
| HLTV.org | Terms s.2.2 forbid commercial exploitation of the site or content and forbid data mining or web scraping; s.3.1 claims all content as HLTV's or licensors'; Danish law — [HLTV terms](https://www.hltv.org/terms) | Path-specific disallows for all agents, no AI bot rules, no ai.txt or tdmrep — [robots.txt](https://www.hltv.org/robots.txt) |
| Dust2.us | Same clause set (operator Better Collective A/S, Denmark): personal limited licence, no data mining or scraping, no commercial exploitation, no business use of materials; effective October 2023; Danish law — [Dust2 terms](https://www.dust2.us/terms) | Only `/out*` disallowed — [robots.txt](https://www.dust2.us/robots.txt) |
| Refrag | Terms (last updated 28 Jan 2022): content for personal, non-commercial use; no copying, aggregating or republishing for commercial purposes without written permission; no automated access, data mining, robots or scrapers; no use for a competing or revenue-generating endeavour — [Refrag Terms of Service](https://wiki.refrag.gg/en/terms-of-service) | Allows all agents; no AI signals — [robots.txt](https://refrag.gg/robots.txt) |
| Leetify | Terms page (effective 3 June 2019) is short; a keyword scan found no clause on scraping, copying or AI — [Leetify Terms](https://leetify.com/terms-of-service) | Disallows GPTBot, ChatGPT-User, Google-Extended, FacebookBot and Omgilibot site-wide — [robots.txt](https://leetify.com/robots.txt) |
| Dignitas | Content may not be reproduced without written consent; personal non-commercial download with source acknowledgement only; systematic retrieval by spiders, robots or "intelligent agents" and compiling a database from the content are prohibited; New Jersey law — [Dignitas terms](https://dignitas.gg/terms) | `User-agent: *` with no rules; meta robots index,follow — [robots.txt](https://dignitas.gg/robots.txt) |
| ProSettings | Legal notice: content and structure are copyrighted; any reproduction of information or data, especially texts, needs prior written consent; operator Wloka Digital GmbH, Germany — [ProSettings legal notice](https://prosettings.net/legal-notice/) | Filter and WordPress paths disallowed; no AI rules — [robots.txt](https://prosettings.net/robots.txt) |
| Profilerr | Terms summary page says use of materials is permitted when a link to Profilerr is provided; "all rights reserved" footer; full terms and IP page not read — [Profilerr terms](https://profilerr.net/terms/) | Empty `Disallow:` (everything allowed) — [robots.txt](https://profilerr.net/robots.txt) |
| Tradeit.gg | Platform content is Tradeit's exclusive property and may not be copied or used without written consent; personal limited licence; Delaware law; effective March 2021 — [Tradeit terms](https://tradeit.gg/tos) | Account paths and search queries disallowed; no AI rules — [robots.txt](https://tradeit.gg/robots.txt) |
| BLAST.tv | Terms page not located | Allows all agents except YisouSpider — [robots.txt](https://blast.tv/robots.txt) |
| Pley.gg | Terms page not located | WordPress/API paths disallowed; meta robots allows unlimited snippets; no AI rules — [robots.txt](https://pley.gg/robots.txt) |
| csnades.gg | See section 5 | See section 5 |
| Skin.Club, Total CS | Not checked: Skin.Club returned 403 to automated requests; totalcsgo.com returned 404 for robots.txt | n/a |

- None of the sites sampled returned a valid `ai.txt` or TDMRep file (404, or an HTML page in place of the file), and no `noai`, `tdm-reservation` meta tag or TDM/X-Robots header was found on the pages sampled — checks above; e.g. [refrag.gg/robots.txt](https://refrag.gg/robots.txt), [blast.tv/robots.txt](https://blast.tv/robots.txt)
- [settled] Under Article 4(3) of Directive 2019/790 the TDM exception applies only if use "has not been expressly reserved by their rightholders in an appropriate manner, such as machine-readable means in the case of content made publicly available online" (nv) — [Directive (EU) 2019/790](https://eur-lex.europa.eu/eli/dir/2019/790/oj)
- [uncertain] The Hamburg Higher Regional Court (10 Dec 2025, 5 U 104/24, Kneschke v LAION) dismissed the photographer's appeal and held that a natural-language reservation in website terms did not meet the machine-readability requirement for downloads made in 2021; commentators stress it does not settle what counts as machine-readable today — [Kluwer Copyright Blog, LAION Round 2](https://legalblogs.wolterskluwer.com/copyright-blog/laion-round-2-machine-readable-but-still-not-actionable-the-lack-of-progress-on-tdm-opt-outs-part-1/); [Technology's Legal Edge](https://www.technologyslegaledge.com/2025/12/robert-kneschke-v-laion-judgment-of-10-december-2025-ref-5-u-104-24/)
- [uncertain] Advocate General Szpunar (C-250/25, 3 Nov 2026, non-binding) is reported as saying a reservation must be machine-readable and reliably understandable by state-of-the-art technology, that robots.txt and Google-Extended qualify, and that a natural-language reservation in terms and conditions might also qualify — [PPC Land summary of the Opinion](https://ppc.land/googles-gemini-can-infringe-press-rights-in-2-ways-eu-court-adviser-says/)
- Polish commentary: a robots.txt reservation appears to satisfy the Polish opt-out requirement, whereas a notice on a web page is doubtful because a TDM program must be able to link the reservation to the work — [Osborne Clarke Poland, 11 Feb 2025](https://www.osborneclarke.com/pl/news/prawo-autorskie-w-polsce-nowe-trudnosci-dla-artystow-i-generatywnej-sztucznej-inteligencji)
- There is still no agreed standard: the Commission consulted on machine-readable opt-out protocols (closed 23 Jan 2026) under AI Act Art. 53(1)(c) and the GPAI Code of Practice, and published a feasibility study on an EU-level TDM opt-out registry on 13 July 2026 — [SCL on the consultation](https://www.scl.org/european-commission-consults-on-protocols-for-reserving-rights-from-text-and-data-mining-under-the-ai-act-and-the-gpai-code-of-practice/); [Commission: feasibility study on an EU-level registry](https://digital-strategy.ec.europa.eu/de/library/new-feasibility-study-introducing-eu-level-registry-text-and-data-mining-opt-out)

### Inferences
- For these sites the answer to (b), (c) and (d) is no verbatim text: not in the repo, and not as displayed passages beyond a short attributed quotation. (a) Reading by a person and writing facts in own words with a link is allowed everywhere; it involves no restricted act.
- Because the legal weight of terms-of-use reservations is contested, treat an express scraping or AI clause in terms (HLTV, Dust2, Refrag, Dignitas, FACEIT, Fandom) as an effective reservation for any automated ingestion, even where robots.txt is silent.
- Profilerr's "use with a link" wording is the only express reuse permission found, but it is vague; treat as paraphrase-plus-link until the full terms are read.
- Esports news items may be "press publications" protected by the publishers' right (Art. 15 of the Directive); facts, hyperlinks and very short extracts fall outside it, which fits the paraphrase-and-link practice.

### Gaps
- Terms of BLAST.tv, Pley.gg, Skin.Club and Total CS were not located or not reachable; assume all rights reserved.
- Leetify's terms were keyword-scanned only; its API developer guidelines ([blog post](https://leetify.com/blog/leetify-api-developer-guidelines)) were not read.
- The Dutch decision DPG Media v HowardsHome (2024) on robots.txt as a reservation was not verified.
- Whether breaching website terms makes access "unlawful" for the TDM exception is unresolved.

## 5. Grenade lineup databases (csnades.gg) and the sui generis database right

### Takeaway
A single lineup (where to stand, where to aim, how to throw) is a fact and free to describe in own words with own media, but a curated lineup collection can be protected as a database, and its videos, images and descriptions are protected works. Bulk or systematic copying of a lineup site is the clearest "forbidden" case; link to it instead.

### Cited Findings
- csnades.gg publishes no terms-of-use page; the only legal link on the homepage is a privacy page — [csnades.gg](https://csnades.gg/)
- csnades.gg robots.txt (30 Nov 2026) contains only Cloudflare's content-signals notice: it defines "search", "ai-input" (which names retrieval-augmented generation and grounding) and "ai-train", and declares that restrictions expressed through content signals are express reservations of rights under Article 4 of Directive 2019/790. The file sets no actual signal value and no crawl rule, and by its own wording an absent signal neither grants nor restricts permission — [csnades.gg/robots.txt](https://csnades.gg/robots.txt)
- [settled] Database Directive Art. 7(1): the maker of a database showing "a substantial investment in either the obtaining, verification or presentation of the contents" may prevent extraction or re-utilisation "of the whole or of a substantial part, evaluated qualitatively and/or quantitatively"; Art. 7(5) also bars repeated and systematic extraction of insubstantial parts that conflicts with normal exploitation; term 15 years (Art. 10); the right benefits only EU-based makers (Art. 11) (nv) — [Directive 96/9/EC](https://eur-lex.europa.eu/eli/dir/1996/9/oj)
- [settled] Investment in creating the data does not count, only investment in obtaining, verifying or presenting existing material — [CJEU C-203/02 British Horseracing Board v William Hill](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62002CJ0203) (nv)
- [settled] Copying by a specialised search engine infringes the right only where it adversely affects the maker's investment — [CJEU C-762/19 CV-Online Latvia v Melons](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62019CJ0762) (nv)
- [settled] Where a database is protected neither by copyright nor by the sui generis right, the Directive does not limit contractual restrictions on its use — [CJEU C-30/14 Ryanair v PR Aviation](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62014CJ0030) (nv)
- Poland implements the right in the Act of 27 July 2001 on the protection of databases; the 2024 amendment added a TDM exception for databases with a machine-readable opt-out (Art. 8a) and a research TDM exception (Art. 8b) — [Act of 26 July 2024, Dz.U. 2024 poz. 1254](https://eli.gov.pl/api/acts/DU/2024/1254/text.html)

### Inferences
- [uncertain] Whether a lineup site's investment counts is arguable: lineups recorded by its own staff are "created" data (BHB logic), while collecting, testing and presenting community or pro lineups is obtaining, verification and presentation. Assume protection exists if the maker is EU-based.
- Taking a handful of lineups as ideas and re-recording them is an insubstantial part and uses unprotected facts. Systematically mirroring all lineups for a map, or copying titles, descriptions, thumbnails or videos, risks both the sui generis right and copyright.
- Safe practice: own lineup notes written from the team's own testing in-game, own screenshots or clips, and a link to the lineup page as "see also"; no automated collection.

### Gaps
- The operator and country of establishment of csnades.gg were not identified, so entitlement to the sui generis right is unknown.
- No case law found on game-tactic or lineup collections as databases.

## 6. YouTube: downloading videos or transcripts, API terms, copyright in transcripts, summarising in own words

### Takeaway
YouTube's terms forbid downloading and automated access (scraping transcripts included) and its API policies forbid storing audiovisual content, scraping and creating derived data, so transcripts should not be harvested or stored. Watching a coaching video and writing its ideas in own words with a link is permitted; the spoken commentary itself is a protected work, so a transcript is a copy of it.

### Cited Findings
- [settled] YouTube Terms of Service (EEA version, provided by Google Ireland): users may not access, reproduce, download, distribute or otherwise use content except as authorised by the service, with written permission, or as permitted by law; may not access the service by automated means such as robots or scrapers except public search engines following robots.txt, with written permission, or as permitted by law; viewing is for personal, non-commercial use — [YouTube Terms of Service](https://www.youtube.com/static?template=terms&hl=en&gl=PL)
- Uploaders license other users only to the extent a feature of the service enables it — [YouTube Terms of Service](https://www.youtube.com/static?template=terms&hl=en&gl=PL)
- youtube.com robots.txt disallows `/api/`, `/timedtext_video`, `/get_video`, `/youtubei/` and similar endpoints for all agents — [youtube.com/robots.txt](https://www.youtube.com/robots.txt)
- YouTube API Services Developer Policies: clients must not store copies of audiovisual content without written approval (III.E.1); non-authorised API data may be stored no longer than 30 days (III.E.4); clients must not scrape YouTube or obtain scraped YouTube data (III.E.6); must not use API data to create new or derived data or metrics (III.E.4.h); must show YouTube as the source and keep links intact (III.F.2, III.I.4). The policies do not mention AI training or transcripts by name — [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- [settled] Polish copyright protects any creative expression "ustalony w jakiejkolwiek postaci", expressly including works expressed in words; but "Ochroną objęty może być wyłącznie sposób wyrażenia; nie są objęte ochroną odkrycia, idee, procedury, metody i zasady działania" — [Copyright Act Art. 1 ust. 1, 2 and 2(1)](https://lexlege.pl/ustawa-o-prawie-autorskim-i-prawach-pokrewnych/art-1/)
- [settled] Even an 11-word extract can be a protected reproduction in part if it expresses the author's own intellectual creation — [CJEU C-5/08 Infopaq](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62008CJ0005) (nv)

### Inferences
- A coach's spoken explanation is an original spoken work; a transcript (manual or auto-generated) reproduces it, and storing or showing it needs permission or an exception. Short attributed quotations are possible (section 9).
- [uncertain] The "permitted by law" carve-outs in the terms leave room to argue that the TDM exception allows automated analysis of a video one can lawfully watch, absent a machine-readable reservation; YouTube's robots.txt blocks the caption endpoints for all agents, which reads as a reservation. Do not rely on this.
- Workable practice: a person watches, writes the tactic in own words and own structure, stores title, channel, URL and timestamp, and the app shows a link (or the official embed) rather than text from the video.
- Asking the creator for permission is realistic for small coaching channels and converts the source to Tier 1 if they agree in writing to a CC licence.

### Gaps
- The date shown on the EEA terms differed by locale in this session (2022 and 2023 versions were served); the current effective date was not pinned down.
- No court decision found on copyright in auto-generated captions or on transcript scraping in the EU.

## 7. Reddit, Steam forums and Discord

### Takeaway
Reddit blocks all crawlers, reserves commercial and AI use of public content for licensed partners and bars model training on user content through its API without rightsholder permission; users keep copyright in their posts. Treat Reddit, Steam forum and Discord content as ideas to paraphrase with a link (Reddit, Steam) or as off-limits (Discord messages).

### Cited Findings
- reddit.com robots.txt disallows everything for all agents and points to the Public Content Policy — [reddit.com/robots.txt](https://www.reddit.com/robots.txt)
- Reddit Public Content Policy: public content may be used for non-commercial purposes such as learning and community, but commercial uses need an agreement with Reddit; it describes scraping and bulk collection for generative AI as misuse; licensees must stop using posts and comments that users delete; researchers keep access — [Reddit Public Content Policy](https://support.reddithelp.com/hc/en-us/articles/26410290525844-Public-Content-Policy)
- Reddit's 2023 Data API Terms exclude using user content to train a machine learning or AI model without the express permission of the rightsholders — [The Register, 18 Apr 2023](https://www.theregister.com/2023/04/18/reddit_charging_ai_api/)
- Reddit's 2024 policy made use of its public data for AI training subject to a contract; research and non-commercial access continues — [TechCrunch, 9 May 2024](https://techcrunch.com/2024/05/09/reddit-locks-down-its-public-data-in-new-content-policy-says-use-now-requires-a-contract)
- A New York federal court allowed Reddit's anti-circumvention (DMCA) claims against Perplexity and SerpApi over bulk taking of user content to proceed (reported 31 July 2026) — [Bloomberg Law](https://news.bloomberglaw.com/ip-law/reddit-advances-ai-scraping-suit-against-perplexity-serpapi)
- Discord Developer Policy (effective 8 July 2024): do not mine or scrape data from Discord services; do not use message content obtained through the APIs to train machine learning or AI models, including LLMs, without Discord's express permission; do not sell or license API data — [Discord Developer Policy](https://support-dev.discord.com/hc/en-us/articles/8563934450327-Discord-Developer-Policy)
- Steam forums are covered by the SSA user-generated-content clause (licence to Valve only) and the SSA ban on automation — [Steam Subscriber Agreement](https://store.steampowered.com/subscriber_agreement/)

### Inferences
- Reddit: no scraping, no API ingestion for the index or fine-tuning; a person may read a thread, write the idea in own words and link the permalink. If the project turns commercial, even API-based display needs a Reddit agreement.
- Discord: messages are not public web content and often personal data; do not ingest. Use only with the author's written permission (for example a coach donating their own notes under CC BY).
- Posts name individuals and carry usernames; store the permalink, not the username, to limit personal data.

### Gaps
- redditinc.com (Data API Terms, User Agreement) could not be opened with any tool in this session; the API wording above is from press reports, not the primary text.
- A newer Discord policy document with an effective date of 1 July 2026 appeared in search results but was not read.

## 8. Pro demos and statistics: HLTV, FACEIT, and whether statistics computed from demos are free to publish

### Takeaway
Match facts and statistics the team computes itself from demo files are not copyright-protected and can be published; the constraints come from how demos and data are obtained (HLTV and FACEIT forbid scraping, commercial exploitation and AI training on their content) and from the database right in their compiled statistics. Copying HLTV's or FACEIT's own computed ratings and tables at scale is not allowed.

### Cited Findings
- HLTV terms: no commercial exploitation of the website or any content; no data mining or web scraping; no building a similar or competing service from it; content owned by HLTV or licensors; Danish law — [HLTV terms](https://www.hltv.org/terms)
- FACEIT Terms of Service (updated 1 Sept 2026): site content is for personal, non-commercial use; copying or republishing needs written permission; data mining, scraping and robots are prohibited; site content must not be used to train large language models or other AI without explicit prior written approval; training or contributing data to AI models using the site or services needs prior written consent; English law — [FACEIT Terms of Service](https://www.faceit.com/en/terms)
- FACEIT's Data API gives programmatic access to public FACEIT information with an API key created in the developer portal — [FACEIT Data API docs](https://docs.faceit.com/docs/data-api/)
- [settled] Sporting events as such are not works: they follow rules of the game that leave no room for creative freedom — [CJEU C-403/08 and C-429/08 FA Premier League](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62008CJ0403) (nv)
- [settled] Fixture and match data are protected by copyright only if selection or arrangement is the author's own intellectual creation; skill and labour in creating data are irrelevant — [CJEU C-604/10 Football Dataco v Yahoo](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62010CJ0604) (nv)
- [settled] Polish law: ideas, procedures, methods and principles of operation are not protected — [Copyright Act Art. 1 ust. 2(1)](https://lexlege.pl/ustawa-o-prawie-autorskim-i-prawach-pokrewnych/art-1/)

### Inferences
- Statistics derived by the project's own parser from a demo are facts produced by the project; publishing them is free under copyright. Player names and Steam IDs are personal data and need a GDPR basis, especially for non-professional players.
- Downloading demos one by one as a normal user is use of the site; automated bulk download from HLTV breaches its terms, and using HLTV-sourced material in a commercial product conflicts with the no-commercial-exploitation clause. Prefer demos from the players themselves (the project's upload flow), tournament organisers' official releases, or FACEIT's API under its terms.
- HLTV ratings, rankings and curated tables are HLTV's compiled data: cite single figures with a link if needed; do not copy tables.
- Fine-tuning on FACEIT or HLTV site content is expressly excluded by FACEIT's terms and by HLTV's data-mining clause.

### Gaps
- FACEIT's separate developer/API terms (attribution, commercial use, storage limits) were not found.
- Ownership and licence terms of GOTV demo files published by tournament organisers were not researched; no organiser terms were read.

## 9. EU and Polish law: TDM exceptions, quotation, idea/expression, database right, case law, AI Act

### Takeaway
Poland implemented the TDM exceptions in Articles 26(2) and 26(3) of the Copyright Act (in force 20 September 2024); the final text has no special rule for generative AI and permits only reproduction for mining, subject to a machine-readable opt-out, so it does not cover showing text to users or publishing it in a repo. Display rests on open licences, the quotation right (Art. 29, with author and source under Art. 34) or the fact/expression distinction; the AI Act's copyright duties fall on model providers, not on a team that deploys an open-weight model with RAG.

### Cited Findings
- [settled] Directive 2019/790 Art. 2(2) defines TDM as any automated analytical technique analysing text and data to generate information such as patterns, trends and correlations; Art. 3 covers research organisations and cultural heritage institutions (scientific research, lawful access, no opt-out); Art. 4 covers anyone for "lawfully accessible" works, lets copies be kept "for as long as is necessary for the purposes of text and data mining", and yields to an express reservation (nv) — [Directive (EU) 2019/790](https://eur-lex.europa.eu/eli/dir/2019/790/oj)
- [settled] Polish definition (Art. 6 ust. 1 pkt 22): TDM is analysis "wyłącznie przy zastosowaniu zautomatyzowanej techniki" of digital text and data to generate information including patterns, trends and correlations — [Act of 26 July 2024, Dz.U. 2024 poz. 1254](https://eli.gov.pl/api/acts/DU/2024/1254/text.html)
- [settled] Art. 26(3) ust. 1: "Wolno zwielokrotniać rozpowszechnione utwory w celu eksploracji tekstów i danych, chyba że uprawniony zastrzegł inaczej." Ust. 2: the reservation is made "wyraźnie i odpowiednio do sposobu, w jaki utwór został udostępniony"; for works available online it must be "w formacie przeznaczonym do odczytu maszynowego" within the meaning of the 2021 open data act, with metadata. Ust. 3: copies may be kept "wyłącznie w celu eksploracji tekstów i danych, tak długo, jak jest to konieczne" — [Act of 26 July 2024](https://eli.gov.pl/api/acts/DU/2024/1254/text.html)
- [settled] Art. 26(2): cultural heritage institutions and the higher-education and science entities listed in Art. 7 ust. 1 pkt 1, 2 and 4-8 of the Higher Education and Science Act may reproduce works for TDM for scientific research, if not done for direct or indirect financial gain; copies may be stored for research and verification with access security — [Act of 26 July 2024](https://eli.gov.pl/api/acts/DU/2024/1254/text.html)
- [settled] The enacted text does not mention generative AI or AI models at all; the 2024 government draft had proposed excluding generative-AI training from the exception, which drew criticism — [Act of 26 July 2024](https://eli.gov.pl/api/acts/DU/2024/1254/text.html); [prawo.pl on the draft](https://www.prawo.pl/biznes/propozycja-uregulowania-stosowania-ai-w-prawie-autorskim-kontrowersje,525737.html)
- The act was published on 19 August 2024 and entered into force one month later, on 20 September 2024 — [Dz.U. 2024 poz. 1254](https://eli.gov.pl/eli/DU/2024/1254/ogl/pol/pdf); [Wolters Kluwer commentary](https://assets.contenthub.wolterskluwer.com/api/public/content/E-Laskowska-Litak-Niejednolita-nowelizacja-prawa-autorskiego)
- ZAiKS (the Polish authors' society) has published a TDM reservation for its repertoire and gives authors a robots.txt file — [ZAiKS](https://www.zaiks.org.pl/ai/dlaczego-opt-out)
- [settled] Quotation, Art. 29: "Wolno przytaczać w utworach stanowiących samoistną całość urywki rozpowszechnionych utworów ... w zakresie uzasadnionym celami cytatu, takimi jak wyjaśnianie, polemika, analiza krytyczna lub naukowa, nauczanie lub prawami gatunku twórczości." — [Copyright Act Art. 29](https://lexlege.pl/ustawa-o-prawie-autorskim-i-prawach-pokrewnych/art-29/)
- [settled] Art. 34: permitted use is allowed "pod warunkiem wymienienia imienia i nazwiska twórcy oraz źródła. Podanie twórcy i źródła powinno uwzględniać istniejące możliwości." — [Copyright Act Art. 34](https://lexlege.pl/ustawa-o-prawie-autorskim-i-prawach-pokrewnych/art-34/)
- [settled] CJEU on quotation: the quoting material need not itself be a protected work (Painer); the user must intend to enter into "dialogue" with the quoted work (Pelham); quoting by hyperlink is possible (Spiegel Online) (nv) — [C-145/10 Painer](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62010CJ0145); [C-476/17 Pelham](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62017CJ0476); [C-516/17 Spiegel Online](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62017CJ0516)
- [settled] Idea/expression: Art. 1 ust. 2(1) of the Polish act (quoted in section 6); purely informative content may lack originality (nv) — [C-469/17 Funke Medien](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62017CJ0469)
- [uncertain] AG Szpunar's Opinion in C-250/25 Like Company v Google (3 Nov 2026), the CJEU's first generative-AI case, as reported: the training questions should be inadmissible as hypothetical; he nonetheless "tends to think" Art. 4 covers training in principle, subject to lawful access (no pirate sources, no circumvention of paywalls or bot blocks) and a machine-readable opt-out; he doubts that a trained model stores copies. Judgment is expected around mid-2027 — [CJEU notice](https://curia.europa.eu/site/jcms/p1_1000088866/en/); [PPC Land](https://ppc.land/googles-gemini-can-infringe-press-rights-in-2-ways-eu-court-adviser-says/); [Pinsent Masons, 5 Nov 2026](https://www.pinsentmasons.com/en-gb/out-law/news/in-depth-eu-copyright-law-applies-gen-ai-offered-cjeu-adviser)
- [uncertain] Germany: Munich Regional Court I (11 Nov 2025, 42 O 14139/24, GEMA v OpenAI) held that memorised lyrics in model parameters and their output are reproductions and that the TDM exceptions did not cover this; appeal pending at the Munich Higher Regional Court — [CMS](https://cms.law/en/deu/legal-updates/gema-vs.-openai-munich-regional-court-i-issues-landmark-copyright-decision); [Hogan Lovells tracker](https://digital-client-solutions.hoganlovells.com/resources/ai-litigation-case-law-tracker/case/gema-v-openai/decision/9)
- No Polish court decision or official interpretation of Art. 26(3) was found as of November 2026 — [search of Polish sources; e.g. Osborne Clarke Poland](https://www.osborneclarke.com/pl/news/prawo-autorskie-w-polsce-nowe-trudnosci-dla-artystow-i-generatywnej-sztucznej-inteligencji)
- European Parliament adopted a resolution on copyright and generative AI (P10_TA(2026)0066, 10 March 2026); the Commission is still running the process to agree opt-out protocols — [Commission follow-up document](https://data.europarl.europa.eu/distribution/doc/SP-2026-07-27-TA-10-2026-0066_en.pdf)
- [settled] AI Act Art. 53(1)(c)-(d): providers of general-purpose AI models must have a copyright compliance policy that honours Art. 4(3) reservations and must publish a training-content summary; the open-source exemption removes only the documentation duties, not these two (nv) — [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj); [Arnold & Porter, Aug 2025](https://www.arnoldporter.com/en/perspectives/advisories/2025/08/does-your-company-have-eu-ai-act-compliance-obligations)
- A downstream modifier becomes a model provider only if the modification significantly changes the model; the Commission's indicative threshold is more than one third of the original model's training compute, and duties then cover only the modification — [Arnold & Porter, Aug 2025](https://www.arnoldporter.com/en/perspectives/advisories/2025/08/does-your-company-have-eu-ai-act-compliance-obligations)
- The Digital Omnibus on AI entered into force on 27 July 2026; Art. 50 transparency duties (telling users they are interacting with AI) apply from 2 August 2026, with a grace period to 2 December 2026 for marking outputs of generative systems already on the market — [Lewis Silkin, 27 July 2026](https://www.lewissilkin.com/insights/2026/07/27/the-digital-omnibus-on-ai-enters-into-force-today-102nedo); [Ropes & Gray, Aug 2026](https://www.ropesgray.com/en/insights/viewpoints/102nfqm/you-talkin-to-me-operationalising-the-eu-ai-acts-transparency-obligations)

### Inferences
- What each exception gives the project: Art. 26(3) allows automated copying for analysis (embedding, classification, LLM-assisted extraction of facts) of lawfully available pages with no machine-readable opt-out, and the copies must go once the mining is done. It does not authorise keeping verbatim third-party text in order to show it, publishing it on GitHub, or communicating it to users.
- Art. 26(2) belongs to the university, for non-profit scientific research. Two students building something that "may become a product" and is shown to outside users should not rely on it; plan on Art. 26(3) plus opt-out checks.
- Quotation can cover a short, attributed extract inside the team's own note or an answer that discusses it, with author and source named. [uncertain] Whether a machine-generated answer satisfies the "dialogue" and "own work" elements is untested, so quotations are safer inside human-written notes than assembled at run time.
- Tactics, timings, positions, utility set-ups and game mechanics are ideas, methods and facts; anyone may restate them. Protection attaches to a guide's wording, structure, selection, images and video.
- AI Act: the team is a deployer (and provider of a small AI system built on someone else's open-weight model), not a GPAI model provider; QLoRA fine-tuning is far below the one-third compute threshold, so Art. 53 copyright-policy and training-summary duties do not attach. The Art. 50 duty to tell users they are talking to an AI does apply to the app. Keeping a provenance manifest is still sensible because it is what a copyright policy would require if the project grew.

### Gaps
- The consolidated Polish Copyright Act (Dz.U. 2025 poz. 24) is published as PDF and could not be machine-read here; Art. 1, 29 and 34 were read on a legal-text portal, and Art. 3, 4, 27 and 35 were not re-read.
- The full text of the AG Opinion was not readable (PDF only); its content is taken from a press-release page and two secondary summaries, which is a real limitation for a document this recent.
- No Polish guidance found on whether a terms-of-use clause counts as a valid reservation under Art. 26(3) ust. 2.

## 10. RAG specifics: is storing text in a retrieval index and displaying excerpts reproduction or communication to the public, and how does it differ from training?

### Takeaway
RAG is legally harder to defend than training when it involves protected text: a persistent index of verbatim chunks is a reproduction that the TDM exception covers only for analysis, and showing recognisable excerpts or close paraphrases to users is a separate act that needs a licence, a quotation or unprotected content. The first CJEU guidance (AG Opinion, November 2026) points the same way: reuse of facts in different words is free, recognisable reuse of expression is not.

### Cited Findings
- [uncertain] AG Szpunar on retrieval, as reported: real-time retrieval makes temporary copies; the TDM exception does not cover them, but the temporary-copy exception in Art. 5(1) of Directive 2001/29 can if the use is lawful, which depends on how the page was accessed and on the form of the final answer — [PPC Land](https://ppc.land/googles-gemini-can-infringe-press-rights-in-2-ways-eu-court-adviser-says/); [Pinsent Masons](https://www.pinsentmasons.com/en-gb/out-law/news/in-depth-eu-copyright-law-applies-gen-ai-offered-cjeu-adviser)
- [uncertain] AG Szpunar on outputs, as reported: a short summary of factual content presented differently is not a reproduction; an answer reflecting an article's distinctive arrangement, structure and phrasing may be one even if reworded, so paraphrase alone is not a safe harbour; liability also arises where content was reached by circumventing a paywall or bot-blocking measure; leaving content openly accessible is not implied consent to chatbot reuse — [PPC Land](https://ppc.land/googles-gemini-can-infringe-press-rights-in-2-ways-eu-court-adviser-says/)
- [uncertain] On responsibility, as reported: providers are liable where the acts are inherent to their business model or where they lack the measures expected of a reasonably diligent operator; answers that link back and send readers to the source point towards synergy instead of substitution — [PPC Land](https://ppc.land/googles-gemini-can-infringe-press-rights-in-2-ways-eu-court-adviser-says/); [Pinsent Masons](https://www.pinsentmasons.com/en-gb/out-law/news/in-depth-eu-copyright-law-applies-gen-ai-offered-cjeu-adviser)
- The EUIPO study on generative AI and copyright (May 2025) treats RAG as raising licensing questions distinct from training, with uncertainty over copyright versus database-right regimes when content is retrieved from the web — [CMS summary](https://cms.law/en/bih/legal-updates/euipo-unpacks-copyright-risks-in-the-age-of-genai); [Taylor Wessing summary](https://www.taylorwessing.com/en/insights-and-events/insights/2025/05/euipo-study-on-generative-ai-and-copyright)
- Commentary: training, RAG and user-prompted output are different acts and should not be collapsed into one category; any persistent cache of retrieved passages or embeddings is a copy-risk point — [Bonadio et al., World Intellectual Property 2026](https://openaccess.city.ac.uk/id/eprint/38605/1/World%20Intellectual%20Property%20-%202026%20-%20Bonadio%20-%20Preserving%20balance%20in%20the%20EU%20digital%20single%20market%20%20How%20Like%20Company%20could.pdf); [IBA, Copyright's silent frontier](https://www.ibanet.org/Copyrights-silent-frontier)
- United States (context only): SDNY refused on 13 Nov 2025 to dismiss publishers' claim that Cohere's RAG summaries are substitutive copies (Advance Local v Cohere) — [Loeb & Loeb](https://www.loeb.com/en/insights/publications/2025/11/advanced-local-media-llc--v-cohere-inc)
- United States: the Third Circuit on 29 Sept 2026 affirmed that Ross's copying of Westlaw headnotes for a competing, non-generative legal search tool was not fair use — [Haynes Boone](https://www.haynesboone.com/news/alerts/third-circuit-rejects-fair-use-for-rosss-copying-of-westlaw-headnotes); [LawNext](https://www.lawnext.com/2026/10/no-more-than-an-ordinary-copyright-case-3rd-circuit-unseals-its-opinion-in-thomson-reuters-case-against-ross.html)
- United States: no merits ruling yet on whether Perplexity's RAG answers infringe; suits by Dow Jones, the New York Times, Chicago Tribune, Britannica and CNN (filed 28 May 2026) are pending, and a court ordered Perplexity to produce snapshots of its retrieval database — [TechCrunch, 5 Dec 2025](https://techcrunch.com/2025/12/05/the-new-york-times-is-suing-perplexity-for-copyright-infringement); [ACEDS on Britannica v Perplexity](https://aceds.org/the-ai-company-is-the-evidence-now-what-britannica-v-perplexity-teaches-about-rag-and-ual-discovery-aceds-blog/); [Best Lawyers on CNN v Perplexity](https://www.bestlawyers.com/article/cnn-v-perplexity-we-ve-read-the-complaint/8500)

### Inferences
- A static knowledge base is a stronger infringement case than live web retrieval if it holds third-party text: copies are permanent (no temporary-copy exception), kept for display rather than analysis (outside Art. 26(3) ust. 3), and in this project also published on GitHub. The design answer is that the index holds only own notes and open-licensed passages.
- Embeddings of third-party text are less risky than stored chunks, but an index entry is only useful with its text; storing an own-words fact note plus URL gives the same retrieval value without the copy.
- The retrieval database is discoverable evidence (Britannica v Perplexity), so per-passage provenance is worth keeping from day one.
- Citing sources with links helps on substitution and good faith but does not legalise displaying protected text.
- Because a close paraphrase can still infringe, notes derived from one guide should restate facts and reorganise them, ideally combining several sources, not follow one article's structure sentence by sentence.

### Gaps
- No EU or Polish judgment on a static RAG index exists; everything above the AG Opinion is commentary.
- The EUIPO study itself was not read, only law-firm summaries.
- US outcomes turn on fair use, which has no EU equivalent; they indicate litigation risk, not EU law.

## 11. Creative Commons mechanics: compatibility, adaptation versus collection, attribution practice, CC on AI

### Takeaway
Compatibility is one-way: CC BY 4.0 material can go into BY-SA works, BY-SA 3.0 adaptations can be released under BY-SA 3.0 or BY-SA 4.0, and BY-SA material can never be relicensed as CC BY. Separate items side by side form a collection with independent licences; attribution should follow TASL (title, author, source, licence) plus a note of changes.

### Cited Findings
- [settled] BY material may be incorporated into BY-SA works — [CC FAQ](https://creativecommons.org/faq/)
- [settled] For BY-SA material the adapter's licence must be the same licence; later versions (and some ported versions) are allowed — [CC FAQ](https://creativecommons.org/faq/); [CC BY-SA 3.0 legal code s.4(b)](https://creativecommons.org/licenses/by-sa/3.0/legalcode)
- [settled] The original licence always continues to apply to the adapted material; recipients must comply with both licences — [CC FAQ](https://creativecommons.org/faq/)
- [settled] If combining material does not create an adaptation, differently licensed CC content may be combined as long as attribution is given (and any NC term respected); format changes are not adaptations — [CC FAQ](https://creativecommons.org/faq/)
- Attribution content: creator credit, copyright notice, licence notice and link, URI where reasonable; title for pre-4.0 licences; indication of modifications (required in 4.0, for adaptations in 3.0); no implied endorsement; a link to a page holding the details can suffice — [CC FAQ](https://creativecommons.org/faq/)
- TASL (Title, Author, Source, Licence) is CC's recommended attribution pattern (nv) — [CC wiki: Recommended practices for attribution](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution)
- CC on AI: licence conditions have limited application to machine reuse because training is often permitted by copyright law; a more restrictive CC licence is not an effective way to prevent training — [CC legal primer, 15 May 2025](https://creativecommons.org/2025/05/15/understanding-cc-licenses-and-ai-training-a-legal-primer/)
- CC is building "preference signals", a framework outside copyright and outside the licences — [CC legal primer, 15 May 2025](https://creativecommons.org/2025/05/15/understanding-cc-licenses-and-ai-training-a-legal-primer/)
- CC's conservative checklist: BY needs attribution (dataset-level link for training, per-output link for RAG); SA implies same-licence release of models or outputs shared publicly; NC implies no commercial stage anywhere; ND implies not using the work as training data — [Using CC-licensed works for AI training](https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/)

### Inferences
- Target licence for any note that adapts Liquipedia or Fandom text together with own CC BY 4.0 text: CC BY-SA 4.0 (permitted as a "later version" for the 3.0 material and compatible with incoming BY 4.0 text). Credit must still name the BY-SA 3.0 source.
- A JSONL or folder of passages where each record has its own licence field is a collection; the repo's default licence statement must say that third-party passages keep their own licences.
- Avoid NC and ND sources entirely if a commercial product or model fine-tuning is possible.
- The team's own CC BY 4.0 notes impose attribution duties on others (including on the team's future commercial entity if contributors differ); keep a contributor list.

### Gaps
- No court has ruled on ShareAlike and model weights or RAG outputs.
- The CC compatibility chart page was not opened; the rules above come from the FAQ and the 3.0 legal code.

## 12. Practical policy: source tiers, per-passage provenance metadata and takedown handling

### Takeaway
Use five tiers: own notes; open-licensed text with attribution; facts paraphrased from protected sources with a link and no copied text; link-only; forbidden. Store licence, source, retrieval and transformation metadata on every passage, and run a simple notice-and-removal process that also covers the public repository.

### Cited Findings
- Rights map by source class (synthesis of the findings above; each row rests on the sources cited in the named section):

| Source class | (a) Read and paraphrase into own notes | (b) Verbatim in private index | (c) Verbatim in public repo | (d) Show to users | Attribution |
|---|---|---|---|---|---|
| Own notes, CC BY 4.0 | Yes | Yes | Yes | Yes | Team credit and licence |
| Liquipedia text, CC BY-SA 3.0 (s.1) | Yes; close rewrites become BY-SA | Yes | Yes, labelled BY-SA 3.0, kept separate | Yes | Page title, Liquipedia contributors, URL, licence link, changes |
| Fandom CS wiki text, CC BY-SA 3.0 (s.2) | Yes | Yes if copied by hand, not by bot | Yes, same conditions | Yes | Link to article and licence |
| Wiki images, logos, Valve assets (s.1-3) | n/a | No | No | Avoid; radar images tolerated, not licensed | n/a |
| VDC wiki, Steam guides and forums (s.2-3) | Yes, facts in own words | No | No | Link only, or short quotation with author and source | Author, title, URL |
| Commercial guides and media (s.4) | Yes, facts in own words, by a person | No (automated analysis only if no opt-out, then delete) | No | Link; short quotation only inside own note | Site, author, title, URL |
| Lineup databases (s.5) | Yes, single lineups re-tested and re-recorded | No | No | Link only | Site and URL |
| YouTube videos (s.6) | Yes, by watching | No transcripts | No | Link or official embed with timestamp | Channel, title, URL |
| Reddit (s.7) | Yes, ideas in own words | No | No | Permalink only | Permalink |
| Discord (s.7) | Only with author's written permission | No | No | No | n/a |
| HLTV and FACEIT content and tables (s.8) | Single facts with link | No | No | Link only | Site and URL |
| Own statistics from demos (s.8) | Yes | Yes | Yes (mind personal data) | Yes | None required |

- GitHub's own process applies to the public repository if a rightsholder complains there (nv) — [GitHub DMCA Takedown Policy](https://docs.github.com/en/site-policy/content-removal-policies/dmca-takedown-policy)
- [settled] Polish law lets a rightsholder claim cessation, removal of effects and damages, including a lump sum of twice the appropriate licence fee, which the CJEU held compatible with EU law (nv) — [CJEU C-367/15 OTK v SFP](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62015CJ0367)
- Litigation practice shows retrieval databases and logs are demanded as evidence — [ACEDS on Britannica v Perplexity](https://aceds.org/the-ai-company-is-the-evidence-now-what-britannica-v-perplexity-teaches-about-rag-and-ual-discovery-aceds-blog/)

### Inferences
- Tier definitions. Tier 0: own notes (CC BY 4.0), no limits. Tier 1: open-licensed text (CC BY, CC BY-SA; never NC or ND), verbatim allowed everywhere with attribution, stored separately with its licence. Tier 2: facts and ideas from protected sources, written by a person in own words and own structure, with a source link and no copied text; optional single short quotation where the exact wording matters, with author and source. Tier 3: link-only, where terms or opt-outs forbid automated use or the value is in the media itself (YouTube, Reddit threads, lineup pages, HLTV pages). Tier 4: forbidden, meaning bulk scraping, transcripts, verbatim commercial guides, Discord content, paywalled or login-gated content, third-party images and logos, and any NC/ND material.
- Fine-tuning data: use Tier 0 only by default. Tier 1 BY-SA text only if the team accepts publishing a source list and BY-SA-compatible terms for the dataset (and possibly the weights). Tier 2 notes are the team's own expression and are usable. Never Tier 3 or 4 material.
- Per-passage metadata to store: stable passage ID; tier; source URL and permalink or revision ID; page or video title; author or "contributors"; publisher or site; licence identifier (for example `CC-BY-4.0`, `CC-BY-SA-3.0`, `LicenseRef-facts-only`) and licence URL; date retrieved; access method (manual, named API); who wrote or reviewed the note; transformation (`verbatim`, `excerpt`, `adapted`, `own-words`) and description of changes; hash of the stored text; the opt-out check at retrieval time (robots.txt result and date, terms URL and date read, any AI clause); allowed-use flags (`index`, `display`, `redistribute`, `train`); the exact attribution string to render; takedown status and history.
- Repo hygiene: `LICENSE` for code; `data/knowledge/LICENSE.md` explaining the multi-licence layout; `NOTICE` or `ATTRIBUTION.md` generated from the metadata; third-party passages in their own directory; a CI check that rejects any record without licence and source fields or with a Tier 3/4 source and stored text.
- Takedown handling: publish a contact address in the repo and in the app; on a notice, acknowledge, disable the passage in the live index the same day, then assess. If justified, delete it from the knowledge base, rebuild the index, remove it from the default branch and, for verbatim text, from git history, and drop it from any fine-tuning set scheduled for a future run. Keep a log (who, what, when, action). Because the team publishes the knowledge base itself, it cannot rely on hosting safe harbours, so speed and a clean record matter.
- Before any commercial launch: re-check every source's terms (several are "non-commercial" or "no competing service"), ask Liquipedia about LPDB terms, consider written permissions from a few key creators, and have a Polish IP lawyer review Tier 1 share-alike handling and the Valve asset question.
- A visible "AI coach" disclosure and source cards on every answer meet the Art. 50 transparency duty and the attribution duties at once.

### Gaps
- No precedent for share-alike obligations on LLM answers or weights; the policy takes the cautious reading.
- Personal-data rules (GDPR) for usernames, Steam IDs and player names in sources and demos were outside this research and need their own check.
- Whether invited test users count as "the public" was not researched; the policy assumes they do.
