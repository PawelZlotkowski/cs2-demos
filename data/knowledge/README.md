# Coach knowledge base (T30)

Markdown the coach searches with the `search_knowledge` tool (plan §7, T30–T32). It is indexed by `python -m app.rag.index` from `apps/api` (`app/rag/ingest.py`), and the index also rebuilds itself when these files change.

## Detection quality update

See the [20 November research](../../docs/coach/DETECTION-QUALITY-RESEARCH-2026-11-20.md) and [source inventory](research-sources-2026-11-20.json). Eight conditional interpretation passages were added in `research/detection-context.md`. They are source-reviewed, pending gameplay validation. `README.md` and `SOURCES.md` are excluded from the text index; the JSON inventory is not coaching content. Existing review metadata is not yet enforced at retrieval time. Ancient coverage and reviewed EN/PL retrieval remain open work under RR11/RR16.

## Layout

```
data/knowledge/
  de_ancient/    callouts, t-side, ct-side, utility, rotations
  de_anubis/     same topics
  de_mirage/     same topics (legacy: out of delivery scope, kept as regression evidence)
  general/       fundamentals (one section per detector topic)
  liquipedia/    fetched pages, CC BY-SA 3.0 (commit only after review, see below)
  SOURCES.md     every source with licence and attribution
```

## Format

Each file starts with flat front matter (not full YAML: `key: value` lines, no quotes or lists, `#` starts a comment), then one passage per `##` heading:

```markdown
---
map: de_anubis        # de_ancient | de_anubis | de_mirage | all
side: any             # T | CT | any
topic: callouts
source: own notes     # or Liquipedia: <page URL>
license: CC-BY-4.0
lang: en
review: draft         # draft | source-reviewed | checked
---

## A anchor

Zones: A site, A main.
Keywords: hold, defend, anchor, bronić, obrona, trzymać
Three to six sentences about one idea...
Sources: https://example.com/guide, https://example.com/other
```

- The ingest reads `map`, `side`, `topic` and `source`; the other keys are for people and the content test.
- Text before the first `##` is not indexed. `###` stays inside its passage. Keep a passage to one idea and under about 150 words.
- A passage may begin with routing lines, in this order, all optional:
  - `Zones: …` (names exactly as in `apps/api/app/maps/zones/*.json`) or `Detectors: …` (the `Finding.detector` values). This helps BM25 match a finding to the right notes. `Zones:` stays visible to the model; `Detectors:` is hidden.
  - `Keywords: …` English and Polish search words (inflected and slang forms welcome). Indexed with a higher weight than the body, never shown to the model.
  - `Sources: …` as the last line: comma-separated URLs. Kept for people, not indexed (a URL containing "ancient" must not make a card match) and not shown to the model.
- The index adds a header from the front matter (map, side, topic) to each passage, so a card need not name its map. Polish and slang query words are mapped to English terms in `apps/api/app/rag/aliases.py`; question words and map names are dropped from the search terms. A search with no map covers Ancient, Anubis and `all`, or the map the question names.
- Write in English. The coach answers in English or Polish; the optional bge-m3 embeddings are multilingual.
- `review` values in use: `draft` (written from general knowledge, not checked), `source-reviewed` (checked against the cited sources, gameplay validation pending), `checked` (a player has checked it in-game). Retrieval does not filter on it yet.
- Passage ids are `K` plus five digits from a hash of the file path and heading (`K10000`–`K99999`), so adding or removing other passages does not change them; renaming a file or heading does, and the old id then stops resolving. Ids from the retired positional scheme (`K1`, `K2`, …) still resolve through the index's alias table.
- The coach may quote a number only from a passage it cited, so check every number you write.
- No exact grenade lineups: they change with patches and belong in-game.

## Counts

`pytest tests/knowledge` (in `apps/api`) checks the front matter, the zone and detector names and the minimum of 40 sections per map.

| Map | Sections |
|---|---|
| Mirage | 58 |
| Anubis | 49 |
| General | 25 |
| Liquipedia | 8 Mirage, 2 Anubis (overview, each site and mid split by T and CT side; the Anubis page has little more than its history) |

## Review status

The original map/general corpus is a first draft written from general CS2 knowledge, not checked in-game. The November detection-context notes have source review, but also need gameplay validation. Before relying on the corpus in evaluation, a player should read each map file, fix callouts that differ from how the team talks, and set `review: checked`. The Stairs section on Mirage notes a likely error in the draft zone polygon.

## Liquipedia

Liquipedia text is CC BY-SA 3.0. `fetch_liquipedia.py` downloads the map pages into `liquipedia/` with attribution front matter, split by heading. The cloud sessions cannot reach liquipedia.net, so run it locally:

```bash
python data/knowledge/fetch_liquipedia.py Mirage Anubis   # --force to refresh
```

It follows the Liquipedia API terms: a User-Agent with the repo URL (set `LIQUIPEDIA_CONTACT` to add an email), gzip, one parse request per 30 seconds, and no re-download of pages already in `liquipedia/`. Read the output before committing: keep only sections that help coaching and leave the attribution in place. Because of share-alike, a derived dataset that includes these sections (for example fine-tuning data, T50) must carry the same licence.
