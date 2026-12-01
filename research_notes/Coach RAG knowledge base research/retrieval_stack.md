# Retrieval stack for a small, self-hosted, bilingual (EN/PL) knowledge base — state at 30 November 2026

Reading conventions. Every number carries the page it was read from. "(search summary)" means the figure came from a search-result digest and the page itself was not opened; treat those as leads. "(pre-2025)" marks sources that may be superseded. "n/v" means not verified in this pass. Observations about the current implementation come from `C:\Users\pawel\Documents\cs2-demos-studio\apps\api\app\rag\index.py` (read directly): FTS5 `porter unicode61` over `title` and `text`, an OR query of quoted terms, bge-m3 vectors stored as JSON text and compared in a pure-Python loop, 20 candidates per leg, RRF k=60, default k=4, embedded text is `title\ntext` (map, side and topic are stored but not embedded or indexed in FTS), the same text form is used for queries and documents (no query prefix).

## 1. Embedding models for EN+PL retrieval: which is the sensible default?

### Takeaway
Keep bge-m3 as the default: MIT, 568M, 1024-d, no prefixes, proven GGUF path in llama.cpp, and it is the only shortlisted model with a published Polish-question-to-English-passage number. The one challenger worth an A/B on an in-domain set is snowflake-arctic-embed-l-v2.0 (same size, Apache-2.0, higher on English BEIR, on Polish PIRB and on a 150-task multilingual average); Qwen3-Embedding-0.6B tops general multilingual tables but is the weakest of the group on Polish retrieval, and the Jina models are non-commercial.

### Cited Findings

Comparison table (retrieval scores are NDCG@10 unless stated; "MMTEB" = MTEB Multilingual v2).

| Model | Params | Dim | Max tokens | Licence | MMTEB mean (task) / retrieval | Polish: PIRB (41 tasks) / PL-MTEB retrieval (11 tasks) | 150-task multilingual retrieval | llama.cpp / prefixes | Sources |
|---|---|---|---|---|---|---|---|---|---|
| BAAI/bge-m3 | 568M | 1024 | 8192 | MIT | 59.56 / 54.60 | 55.75 / not in table | 56.34 | Community GGUFs; dense only described; no query instruction needed | [BGE-M3 card](https://huggingface.co/BAAI/bge-m3), [Qwen3 card table](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [PolDense paper](https://arxiv.org/html/2609.12913v2), [nomic card table](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) |
| Qwen3-Embedding-0.6B | 0.6B | 1024 (MRL 32–1024) | 32K | Apache-2.0 | 64.33 / 64.64 | 50.71 / 48.59 (avg 62.20) | 54.82 | GGUF; `--pooling last`; query needs `Instruct: {task}\nQuery:{query}`, documents none | [Qwen3 card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [PolDense paper](https://arxiv.org/html/2609.12913v2), [PL-MTEB v2](https://arxiv.org/html/2405.10138v2) |
| Qwen3-Embedding-4B | 4B | 2560 | 32K | Apache-2.0 on the 0.6B card; 4B/8B cards n/v | 69.45 / 69.60 | 59.19 / 56.65 (avg 69.37) | 62.41 | Official GGUF, `--pooling last` | [Qwen3 card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [4B GGUF](https://huggingface.co/Qwen/Qwen3-Embedding-4B-GGUF), [PolDense paper](https://arxiv.org/html/2609.12913v2), [PL-MTEB v2](https://arxiv.org/html/2405.10138v2) |
| Qwen3-Embedding-8B | 8B | 4096 | 32K | as above | 70.58 / 70.88 | 60.93 / 59.21 (avg 70.47) | 63.89 | Official GGUF, `--pooling last` | [Qwen3 card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [8B GGUF](https://huggingface.co/Qwen/Qwen3-Embedding-8B-GGUF), [PolDense paper](https://arxiv.org/html/2609.12913v2) |
| google/embeddinggemma-300m | 0.3B | 768 (MRL 512/256/128) | 2048 | "gemma" (Google Gemma terms; not an OSI licence, read before commercial use) | 61.15 (768-d); QAT Q4_0 60.62, Q8_0 60.93; English v2 69.67 | 55.22 / n/a | 57.85 | GGUF (unsloth); prompts `task: search result \| query: {q}` and `title: {t or "none"} \| text: {d}`; no float16 | [EmbeddingGemma card](https://huggingface.co/google/embeddinggemma-300m), [unsloth GGUF](https://huggingface.co/unsloth/embeddinggemma-300m-GGUF), [PolDense paper](https://arxiv.org/html/2609.12913v2) |
| multilingual-e5-large-instruct | 560M | 1024 | 514 | n/v | 63.22 / 57.12 | non-instruct mE5-large: 57.29 / 52.43 | mE5-large 55.99 | n/v | [Qwen3 card table](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [Salesforce table](https://arxiv.org/html/2510.14274v2), [PolDense paper](https://arxiv.org/html/2609.12913v2), [PL-MTEB v2](https://arxiv.org/html/2405.10138v2) |
| jina-embeddings-v3 | 572M | n/v | n/v | n/v here (Jina's v5 and reranker v3 are CC BY-NC 4.0) | n/a | 57.33 / n/a | 57.42 | n/v | [Jina v5 post](https://jina.ai/news/jina-embeddings-v5-text-distilling-4b-quality-into-sub-1b-multilingual-embeddings), [PolDense paper](https://arxiv.org/html/2609.12913v2) |
| jina-embeddings-v4 | ~3.8–4B (Qwen2.5-VL-3B base) | 2048 (MRL to 128); multi-vector 128 per token | 32,768 | Qwen Research License (card says the first CC-BY-NC-4.0 tag was an error) | 63.62 on Jina's five-benchmark retrieval average | n/a | n/a | Separate GGUF repo | [jina-v4 card](https://huggingface.co/jinaai/jina-embeddings-v4), [Jina v5 post](https://jina.ai/news/jina-embeddings-v5-text-distilling-4b-quality-into-sub-1b-multilingual-embeddings) |
| jina-embeddings-v5-text-small (19 Feb 2026) | 677M (Qwen3-0.6B base) | 1024 (MRL 32–1024) | 32,768 | CC BY-NC 4.0 | 67.0 / 63.28 (Jina five-benchmark avg) | 57.19 / n/a | 59.68 | GGUF: `--embedding --pooling last -ub 32768`; per-task GGUFs | [Jina v5 post](https://jina.ai/news/jina-embeddings-v5-text-distilling-4b-quality-into-sub-1b-multilingual-embeddings), [PolDense paper](https://arxiv.org/html/2609.12913v2) |
| jina-embeddings-v5-text-nano | 239M (EuroBERT-210m base) | 768 | 8192 | CC BY-NC 4.0 | 65.5 / n/a | n/a | 59.20 | Card said mainline llama.cpp did not support it yet; Jina shipped its own branch | [Jina v5 post](https://jina.ai/news/jina-embeddings-v5-text-distilling-4b-quality-into-sub-1b-multilingual-embeddings), [nano card](https://huggingface.co/jinaai/jina-embeddings-v5-text-nano-retrieval) |
| snowflake-arctic-embed-l-v2.0 | 568M | 1024 | 8k | Apache-2.0 | n/a / 58.36; BEIR 55.65, MIRACL 66.00 | 59.22 / 54.29 (avg 58.98) | 59.54 | ONNX on card; XLM-R tag; GGUF n/v | [Snowflake card](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0), [Salesforce table](https://arxiv.org/html/2510.14274v2), [nomic card table](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe), [PolDense paper](https://arxiv.org/html/2609.12913v2), [PL-MTEB v2](https://arxiv.org/html/2405.10138v2) |
| gte-multilingual-base (mGTE) | 305M | 768 | 8k | n/v (sibling reranker is Apache-2.0) | n/a / 56.50; BEIR 51.10, MIRACL 63.40 | n/a | 53.85 | n/v | [Salesforce table](https://arxiv.org/html/2510.14274v2), [nomic card table](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe), [PolDense paper](https://arxiv.org/html/2609.12913v2) |
| nomic-embed-text-v2-moe | 475M total, 305M active | 768 (MRL to 256) | 512 | Apache-2.0 | BEIR 52.86, MIRACL 65.80 | n/a | n/a | Mandatory `search_query:` / `search_document:` prefixes; GGUF n/v | [nomic card](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) |
| sdadas/mmlw-retrieval-roberta-large | 0.4B (435M class) | 1024 | n/v | Apache-2.0 | n/a | 58.46 / 57.23 (v2: 58.35) | n/a | Query prefix `zapytanie: ` | [mmlw card](https://huggingface.co/sdadas/mmlw-retrieval-roberta-large), [PL-MTEB v2](https://arxiv.org/html/2405.10138v2) |
| sdadas/stella-pl-retrieval | ~1.5–2B (stella_en_1.5B_v5 base) | 1024 | not stated | Card lists "Gemma" | n/a | 62.32; 8k variant 62.69 / 61.59; mini-8k 61.29 | n/a | `Instruct: …\nQuery: ` prefix | [stella-pl-retrieval card](https://huggingface.co/sdadas/stella-pl-retrieval), [PolDense paper](https://arxiv.org/html/2609.12913v2), [PL-MTEB v2](https://arxiv.org/html/2405.10138v2) |
| PolDense (17M–1B) and EuroDense-435M (Sept 2026) | 17M–1B; 435M | not stated | 8192 | not stated in the text read | n/a | PolDense-1B 64.11, 400M 63.21, 150M 61.07, 68M 59.01; EuroDense 61.16 (PL) | EuroDense 61.74 (first among sub-1B in that paper) | Ettin encoders / Stella-400M base; GGUF n/v | [PolDense paper](https://arxiv.org/html/2609.12913v2) |
| Pplx-Embed-v1-0.6B / 4B | 0.6B / 4B | n/v | n/v | n/v | n/a | 59.13 / 62.09 (PIRB) | 60.85 / 63.70 | n/v | [PolDense paper](https://arxiv.org/html/2609.12913v2) |

- PIRB baselines in the same table: BM25 45.71, BGE-Multilingual-Gemma2 (9B) 63.26, Harrier-OSS-v1-0.6B 56.45, Voyage-4-Nano 55.15 — [PolDense paper](https://arxiv.org/html/2609.12913v2)
- PL-MTEB (v2 dated 24 Apr 2026, 30 tasks): Qwen3-Embedding-8B has the best average (70.47), but stella-pl-retrieval-8k has the best retrieval score (61.59) — [PL-MTEB v2](https://arxiv.org/html/2405.10138v2)
- PolDense used English–Polish parallel pairs only in the first alignment stage; later training was Polish-only, and no English results are reported for it — [PolDense paper](https://arxiv.org/html/2609.12913v2)
- mmlw-retrieval-roberta-large was trained by distillation from English BGE teachers on 60 million Polish–English pairs; the card does not report English or cross-lingual quality — [mmlw card](https://huggingface.co/sdadas/mmlw-retrieval-roberta-large)
- Conflict: the Salesforce table lists bge-m3 with dimension 4096; the BAAI card and the nomic table say 1024. Use 1024 — [Salesforce table](https://arxiv.org/html/2510.14274v2); contradicted by [BGE-M3 card](https://huggingface.co/BAAI/bge-m3)
- Conflict: a search digest quoted EmbeddingGemma at 66.74 (256-d); the model card itself gives 61.15 at 768-d and 59.68 at 256-d. Use the card — [EmbeddingGemma card](https://huggingface.co/google/embeddinggemma-300m)
- Qwen3 GGUF quirks: community reports from July 2025 said `<|endoftext|>` had to be appended by hand; a later GGUF card says recent llama.cpp builds append it automatically (so a manual append can double it) and that quality drops badly without last-token pooling and the instruction prefix — [r/LocalLLaMA mirror](https://libreddit.winscloud.net/r/LocalLLaMA/comments/1lt18hg/are_qwen3_embedding_gguf_faulty), [smarttasks GGUF card](https://huggingface.co/smarttasks/Qwen3-Embedding-0.6B-GGUF)
- bge-m3 GGUFs exist from several publishers and one fine-tune card serves it with `--pooling cls`; none of the cards seen describe the sparse or ColBERT heads under llama.cpp — [gpustack/bge-m3-gguf](https://huggingface.co/gpustack/bge-m3-gguf), [BGE-m3-ko GGUF](https://huggingface.co/CHKH01/BGE-m3-ko-GGUF)
- The MMTEB paper (Feb 2025) found multilingual-e5-large-instruct (560M) the best public model at the time; that is now dated — [MMTEB paper](https://arxiv.org/html/2502.13595v4)
- Newer large models exist (NVIDIA says llama-embed-nemotron-8b tops MMTEB among open models; undated post) but are far outside the hardware budget — [NVIDIA forum](https://forums.developer.nvidia.com/t/llama-embed-nemotron-8b-model-tops-the-multilingual-text-retrieval-leaderboard/348440)
- A size reference for 0.6B-class GGUFs: Q4_K_M 397 MB, Q8_0 640 MB, BF16 1.2 GB (file listing for a 0.6B Qwen3-based model) — [jina-reranker-v3-GGUF](https://huggingface.co/jinaai/jina-reranker-v3-GGUF)

### Inferences
- Filters for this project: licence (drops all Jina embedders: CC BY-NC or Qwen Research License), size (4B/8B do not fit beside a 12.5 GB LLM and are too slow on CPU), language fit (Polish-specific models are trained to retrieve Polish text; the corpus is English and their English quality is unreported). What remains: bge-m3, snowflake-arctic-embed-l-v2.0, Qwen3-Embedding-0.6B, EmbeddingGemma-300M; watch list pending a licence check: EuroDense-435M, Pplx-Embed-v1-0.6B.
- Qwen3-Embedding-0.6B is a trap for this use: best MMTEB retrieval of the small models (64.64) yet last on PIRB (50.71, below mE5-small-class numbers) and on PL-MTEB retrieval (48.59). Polish questions are half the traffic, so its headline score does not transfer. It also adds the instruction prefix, last-token pooling and the EOS quirk.
- bge-m3 stays the default because it is already wired in, needs no prefixes (the current `Embedder` interface sends the same text form for queries and documents), is MIT, and has direct PL-to-EN evidence (section 2). Changing embedder later is cheap: 5,000 cards of ~200 tokens are about 1M tokens to re-embed.
- arctic-embed-l-v2.0 is the only swap with a consistent edge across three independent tables (PIRB +3.5, 150-task +3.2, BEIR +6.9 over bge-m3) at identical size. Check its query prefix on the card before testing.
- Decide with an in-domain set, not leaderboards: 50–100 questions (half Polish, with slang and callouts), each with the gold card id, scored by recall@4 and recall@20 per leg and fused.

### Gaps
- No published CPU throughput or VRAM figures were found for any of these models under llama.cpp; the only throughput number seen was ~4,000 tokens/s for a 3B embedder on an L4 GPU — [Jina GGUF post](https://jina.ai/news/optimizing-ggufs-for-decoder-only-embedding-models). Measure locally.
- The live PIRB leaderboard ([space](https://huggingface.co/spaces/sdadas/pirb)) renders dynamically and could not be read; PIRB numbers above come from the PolDense paper's table.
- Not verified: licences of PolDense/EuroDense, Pplx-Embed, mE5-large-instruct, jina-v3, gte-multilingual-base; GGUF/llama.cpp support for arctic-embed-l-v2.0, gte-multilingual-base (custom architecture), nomic v2 MoE and the Ettin-based PolDense models.
- A search digest mentioned an "EmbeddingGemma 2" with multimodal features on DeepMind's page; not confirmed.

## 2. Cross-lingual retrieval: Polish question, English passages; translate the query first?

### Takeaway
Multilingual dense models handle Polish-to-English retrieval well (bge-m3: Recall@100 76.3 on MKQA Polish queries against English Wikipedia), while lexical search collapses across languages. The literature is split on query translation; in this app the cheap answer is to do both without an extra LLM call: embed the user's original wording, and have the model write the `search_knowledge` query in English for the BM25 leg.

### Cited Findings
- MKQA (non-English queries, English passages), Recall@100, Polish row: BM25 40.8, mDPR 63.3, mContriever 71.6, mE5-large 76.7, E5-mistral-7b 77.1, OpenAI-3 72.7, M3 dense 76.3, M3 sparse 46.1, M3 multi-vector 76.5, dense+sparse 76.3, all three 76.6; averages over 25 languages: dense 75.1, sparse 45.3, all 75.5 (pre-2025) — [BGE-M3 paper](https://arxiv.org/html/2402.03216v4)
- The same paper explains the sparse result: queries and passages in different languages share very few terms — [BGE-M3 paper](https://arxiv.org/html/2402.03216v4)
- Goworek et al. (Nov 2025): dense retrievers trained for cross-lingual retrieval consistently beat lexical methods; BM25 without translation is near zero for most non-English pairs; document translation adds little to a strong dense model (Nomic v2: 82.6 to 84.7, 88.6 to 92.2, 98.3 to 93.9 Recall@100 on three benchmarks) and badly hurt mE5 on one set (48.3 to 19.5). Polish appears only as a document language with English queries. Query translation was not evaluated — [What Drives Cross-lingual Ranking?](https://arxiv.org/html/2511.19324v1)
- Ranaldi et al. (2025): translating the question (tRAG) can produce wrong queries and misleading answers; multilingual retrieval outperformed it (search summary) — [Multilingual RAG](https://arxiv.org/html/2504.03616v2)
- Amiraz et al. (2025, Arabic–English): retrieval is the bottleneck when query and document languages differ; translating the query gave substantial gains (search summary) — [arXiv 2507.07543](https://arxiv.org/abs/2507.07543v2)
- Monolingual Polish for scale: BM25 scores 45.71 on PIRB against 55–64 for dense models — [PolDense paper](https://arxiv.org/html/2609.12913v2)

### Inferences
- With the current code a Polish question produces Polish OR-terms that match nothing in English cards except shared callouts and loanwords, so RRF silently degrades to dense-only for Polish users. That is the main defect to fix, and it is a query-side fix, not a model swap.
- The coach model already authors the tool query. Stating in the tool description "write `query` in English; keep callout names" gives query translation for zero extra generations. Pass the user's raw question to the dense leg as well (multilingual embedding of the original), so a bad translation cannot remove the right card. Fuse the two legs as today.
- A separate translate-then-search LLM call is not justified: it costs a generation on the only GPU and the evidence for it is mixed.
- Translating the corpus to Polish is not justified: document translation gave small or negative changes for strong dense models, and it doubles the cards to maintain.

### Gaps
- No study was found that measures Polish-query-to-English-passage retrieval for 2025–2026 models (arctic v2, Qwen3, EmbeddingGemma); the only Polish row is the 2024 MKQA table.
- No evidence was found on query translation done by a ~26B local model for gaming slang; the in-domain eval set must cover it.

## 3. Sparse search for Polish and slang

### Takeaway
Because the cards are English, Polish stemming of the index buys nothing; the Polish problem is on the query side. Keep the English Porter index, add a hand-written alias table (Polish slang and inflected forms, callout variants) expanded into the FTS query, and let the model write the lexical query in English. A Polish lemmatiser only becomes relevant if Polish-language cards are added.

### Cited Findings
- FTS5 `porter` is a wrapper over another tokenizer and is documented as designed for English terms only — [SQLite FTS5](https://www.sqlite.org/fts5.html)
- `unicode61` has `remove_diacritics` 0/1/2 (2 removes diacritics correctly for all Latin characters), plus `tokenchars` and `separators` — [SQLite FTS5](https://www.sqlite.org/fts5.html)
- The `trigram` tokenizer gives substring matching, is case-insensitive by default, can remove diacritics, and matches nothing for substrings under three characters — [SQLite FTS5](https://www.sqlite.org/fts5.html)
- `bm25()` accepts per-column weights (constants k1 = 1.2, b = 0.75 are fixed); prefix queries use `term*` and can be indexed with the `prefix` option — [SQLite FTS5](https://www.sqlite.org/fts5.html)
- BEIR-PL found BM25 scores markedly lower for Polish than for English, attributed to inflection (pre-2025; search summary) — [BEIR-PL](https://arxiv.org/abs/2305.19840v2)
- The best PolEval 2022 passage-retrieval system used BM25 over a corpus and queries lemmatised with Morfeusz2 as its first stage, and compared Morfeusz2, spaCy and hybrids (pre-2025; search summary) — [PolEval 2022 paper](https://annals-csis.org/Volume_35/drp/pdf/586.pdf)
- Lucene's Stempel documentation says plain suffix stripping works poorly for Slavic languages and quotes Morfeusz at about 2,000 words/s against Stempel's 200,000 (very old documentation; search summary) — [Lucene Stempel](https://lucene.apache.org/core/4_9_0/analyzers-stempel/overview-summary.html)
- PIRB's authors report that hybrid dense plus sparse improves on dense alone for Polish (pre-2025) — [PIRB paper](https://arxiv.org/abs/2402.13350)

### Inferences
- Recommended practice for this corpus: (1) keep `porter unicode61` for the English text, optionally `remove_diacritics 2`; (2) keep one alias file, for example `molo, mołotow, molotova → molotov`, `flesz, flesza, fleszem → flash flashbang`, `smok, smoka → smoke`, `bombsajt → site`, plus callout variants, and expand matching query words into extra OR-terms before the `MATCH`; (3) English query from the model (section 2). The current `_sparse` already builds an OR list, so the expansion is a dictionary lookup.
- Put the aliases on the card side too: an `aliases:` front-matter field indexed as its own FTS column with a higher `bm25()` weight makes the lexical leg hit on Polish slang without any stemmer, and the same string can be prefixed to the embedded text.
- Polish morphology is the reason a plain alias list needs the inflected forms spelled out. A few dozen slang lemmas times a handful of case endings is still a short list; a prefix match (`flesz*`) on alias keys covers most endings without Morfeusz.
- Trigram tokenizer: useful for typo tolerance and for callouts written with or without spaces; it does not bridge languages ("flesz" shares no trigram with "flash"). Low priority.
- Morfeusz2, spaCy `pl` or a Stempel port are worth their install weight only for a Polish-language index. Not now.

### Gaps
- No source was found for `pystempel` quality or speed, nor a measured comparison of Polish stemmers for retrieval.
- The FTS5 documentation section on synonym handling inside custom tokenizers was beyond the portion read; query-time expansion in Python avoids needing it.
- No published list of Polish CS2 slang was looked for; the alias table has to be written by a player.

## 4. Rerankers

### Takeaway
A reranker is optional at this size and should be added only if the eval shows the right card sitting in the top 20 but outside the top 4. If one is added, bge-reranker-v2-m3 (Apache-2.0, 0.6B) is the only option with first-class llama.cpp `/v1/rerank` support; Qwen3-Reranker-0.6B scores higher but its GGUF conversions have a record of silently wrong scores; the Jina rerankers are non-commercial.

### Cited Findings
- Qwen's own table (top-100 from Qwen3-Embedding-0.6B; columns MTEB-R / CMTEB-R / MMTEB-R / MLDR): first stage alone 61.82 / 71.02 / 64.64 / 50.26; jina-multilingual-reranker-v2-base (0.3B) 58.22 / 63.37 / 63.73 / 39.66; gte-multilingual-reranker-base (0.3B) 59.51 / 74.08 / 59.44 / 66.33; bge-reranker-v2-m3 (0.6B) 57.03 / 72.16 / 58.36 / 59.51; Qwen3-Reranker-0.6B 65.80 / 71.31 / 66.36 / 67.28; 4B 69.76 / 75.94 / 72.74 / 69.97; 8B 69.02 / 77.45 / 72.94 / 70.19 — [Qwen3-Embedding repository](https://github.com/QwenLM/Qwen3-Embedding)
- Jina's own table (BEIR / MIRACL / MKQA): jina-reranker-v3 (0.6B) 61.94 / 66.83 / 67.92; bge-reranker-v2-m3 56.51 / 69.32 / 67.88; Qwen3-Reranker-4B 61.16 / 67.52 / 67.52; mxbai-rerank-large-v2 (1.5B) 61.44 / 57.94 / 67.06; mxbai-rerank-base-v2 (0.5B) 58.40 / 55.32 / 64.24 (search summary of the vendor post) — [Jina reranker v3 post](https://jina.ai/news/jina-reranker-v3-0-6b-listwise-reranker-for-sota-multilingual-retrieval/)
- bge-reranker-v2-m3: Apache-2.0, 0.6B, built on bge-m3, raw score mapped to 0–1 with a sigmoid, card example truncates at 512 tokens — [bge-reranker-v2-m3 card](https://huggingface.co/BAAI/bge-reranker-v2-m3)
- gte-multilingual-reranker-base: Apache-2.0, ~306M, encoder-only, 8192 tokens, 70+ languages, deployable on Infinity and TEI — [gte reranker card](https://huggingface.co/Alibaba-NLP/gte-multilingual-reranker-base)
- mxbai-rerank-base-v2: Apache-2.0, 0.5B, 100+ languages; vendor latency 0.67 s (base) and 0.89 s (large) on an A100 — [mxbai-rerank-base-v2 card](https://huggingface.co/mixedbread-ai/mxbai-rerank-base-v2)
- jina-reranker-v3: CC BY-NC 4.0, 0.6B listwise; its GGUF is driven by a custom `rerank.py` with a separate projector file and Jina's llama.cpp fork, not by `/v1/rerank` — [jina-reranker-v3-GGUF](https://huggingface.co/jinaai/jina-reranker-v3-GGUF)
- Jina's news page lists a reranker v3.5 (May 2026) claimed to beat Qwen3-Reranker-4B on BEIR; licence and GGUF status not checked (search summary) — [Jina news](https://jina.ai/news/)
- llama.cpp server: enable with `--reranking` (the README says it also needs `--embedding --pooling rank`); endpoints `/reranking`, `/rerank`, `/v1/rerank`, `/v1/reranking`; request with `documents` (Jina format, returns `results[].relevance_score`) or `texts` (TEI format); `top_n` supported; bge-reranker-v2-m3 is the README's example; encoder rerankers must fit each whole input inside `--ubatch-size` — [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- Qwen3-Reranker GGUFs: community cards report that generic conversions return near-zero scores and wrong rankings under `/v1/rerank`, and publish "fixed" conversions; one card says all public Q8_0 conversions of the 8B were broken as of July 2026 (search summary for the 8B claim) — [cicaba fixed GGUF](https://huggingface.co/cicaba/Qwen3-Reranker-0.6B-GGUF-llamacpp-fixed), [Voodisss GGUF](https://huggingface.co/Voodisss/Qwen3-Reranker-0.6B-GGUF-llama_cpp)
- Qwen3-Reranker prompt: system message asking for "yes"/"no", user text `<Instruct>: … <Query>: … <Document>: …`, score = probability of "yes" — [Qwen3-Embedding repository](https://github.com/QwenLM/Qwen3-Embedding)
- Effect size on large corpora: Anthropic measured top-20 retrieval failure falling from 2.9% (contextual embeddings plus contextual BM25) to 1.9% with a reranker over 150 candidates (pre-2025) — [Anthropic contextual retrieval](https://www.anthropic.com/news/contextual-retrieval)
- Small-corpus evidence: on a 230-chunk corpus, plain vector search already had 23 of 24 answer chunks in its top 20, and the one miss was a first-stage miss (search summary) — [reranking bake-off](https://dev.to/tridaai/the-reranking-bake-off-499i)
- Cost anecdotes (search summaries, not controlled): about 45 ms p50 for about 2 nDCG points with a cross-encoder over 25 candidates; 8.6 s to rerank 10 chunks with a large bge reranker on CPU; a cited scientific-RAG benchmark where Recall@10 rose after reranking while answer quality fell — [latency budget post](https://dev.to/gabrielanhaia/rerankers-and-the-latency-budget-when-cross-encoders-are-worth-it-3efc), [Splunk reranker post](https://www.splunk.com/en_us/blog/artificial-intelligence/reranker-models.html)
- Cross-lingual reranking gains depended on hard-negative training and were absent on one benchmark — [What Drives Cross-lingual Ranking?](https://arxiv.org/html/2511.19324v1)

### Inferences
- In Qwen's table the three older rerankers score below the first-stage retriever on MTEB-R and MMTEB-R (57–60 against 61.82; 58–64 against 64.64). A 2024 reranker over a good first stage can make English ranking worse. Do not add one on faith.
- This corpus has two properties that shrink reranker value: single-idea cards (little within-passage noise) and a metadata filter that cuts candidates to a few hundred per map. The measurable question is recall@4 against recall@20 on the eval set; if they are close, skip the reranker.
- If the gap is real: bge-reranker-v2-m3 Q8 GGUF behind `llama-server --reranking`, 20 candidates of ~200 tokens (about 4–5k tokens per query). Its MIRACL and MKQA numbers are level with far larger models, which matters for Polish questions.
- Qwen3-Reranker-0.6B is the quality pick only after verifying the GGUF against the Transformers reference on a handful of pairs.

### Gaps
- No trustworthy published CPU latency for a 0.6B reranker over 20–50 short passages was found (one int8 export states a 500 ms p50 design target and explicitly not a measurement — [OneBrain card](https://huggingface.co/onebrain-ai/onebrain-rerank-v1)). Benchmark locally: 20 pairs, warm, p50 and p95.
- No independent benchmark puts all listed rerankers in one table; both tables above are vendor runs. Licence of jina-reranker-v2-base-multilingual and of v3.5 not verified.

## 5. Storage at 1k–5k passages

### Takeaway
Brute-force exact search is the right design; no vector database is needed. The thing to change is the representation: hold one float32 NumPy matrix in memory (5,000 × 1,024 is about 20 MB) and do one matrix product per query, instead of parsing JSON and looping in Python. sqlite-vec is usable on Windows but is still pre-v1 and adds nothing at this size.

### Cited Findings
- sqlite-vec: latest stable 0.1.9 (31 Mar 2026); 0.1.10 alphas up to 18 May 2026 add ANN indexes (rescore, DiskANN, experimental IVF); v0.1.7 (17 Mar 2026) was described as the return after a long hiatus, with a stale documentation site and paused bindings; every release is 0.x — [sqlite-vec releases](https://github.com/asg017/sqlite-vec/releases)
- PyPI has a `win_amd64` wheel for 0.1.9 (292.8 kB), licence MIT/Apache-2.0, the project description is a placeholder — [sqlite-vec on PyPI](https://pypi.org/project/sqlite-vec/)
- Since v0.1.6 (Nov 2024) `vec0` tables support metadata columns usable in the KNN `WHERE` clause (boolean, integer, float, text; `=`, `!=`, comparisons, `IN`), partition-key columns that shard the index, and unindexed auxiliary columns; no `LIKE`/`REGEXP`, no NULLs; a partition key gave about 3x on a 3M-row example (pre-2025) — [sqlite-vec metadata release](https://alexgarcia.xyz/blog/2024/sqlite-vec-metadata-release/index.html)
- sqlite-vec brute-force timings reproduced by a third party from the v0.1.6 era: about 3.55 ms for 10,000 float32 vectors and 38.73 ms for 100,000 at k=10 (search summary) — [SimpleVecDB benchmarks](https://coderdayton.github.io/SimpleVecDB/benchmarks)
- A 2026 third-party run on 5,000 records with 8 tenants: exact sqlite-vec about 3,163 queries/s and Qdrant about 2,577 queries/s, both at recall 1.0 (single run by a competing project; search summary) — [SQLRite performance notes](https://docs.rs/crate/sqlrite/1.0.2/source/docs/performance.md)
- NumPy cosine scan over 10,000 vectors of 384 dimensions: about 4 ms (search summary) — [brute-force retrieval post](https://dev.to/newtorob/brute-force-retrieval-holds-through-5000-memories-then-it-doesnt-5bm3)
- In a 2025 cross-lingual study HNSW raised latency by 40–80% and cut recall by 0.3–3.9% against exact search at its corpus sizes, so exact search was preferred — [What Drives Cross-lingual Ranking?](https://arxiv.org/html/2511.19324v1)
- sqlite-vec is brute force and its latency scales linearly; vectorlite (HNSW in SQLite) claims 3x–100x faster queries on its own small benchmarks (search summary) — [State of vector search in SQLite](https://marcobambini.substack.com/p/the-state-of-vector-search-in-sqlite), [vectorlite](https://github.com/1yefuwang1/vectorlite)
- LanceDB targets multi-million-vector datasets on Arrow storage with approximate indexes (vendor comparison page; search summary) — [FAISS vs LanceDB](https://zilliz.com/comparison/faiss-vs-lancedb)

### Inferences
- Current cost that will bite before 5,000 cards: a 1,024-number JSON vector is roughly 20 KB of text, so an unfiltered query parses on the order of 100 MB of JSON and runs about 5 million Python multiplications. The `map` filter hides this today.
- Smallest fix: store vectors as float32 BLOBs (or keep JSON on disk) and load them once into a normalised NumPy matrix keyed by passage id when the index fingerprint changes; a query is then `matrix @ q` plus `argpartition`, a few milliseconds, with the map/side filter applied as a boolean mask. NumPy is already a transitive dependency of the parser stack in most setups; check before adding it.
- sqlite-vec would give SQL-side filtering in one file, but it is pre-v1, was dormant for over a year, and its metadata filter is the same linear scan. Revisit only if vectors must be searched from SQL.
- LanceDB, Qdrant, pgvector, FAISS and DuckDB VSS solve scale, concurrency or ANN problems this corpus does not have. Not worth adding.

### Gaps
- No like-for-like latency table for LanceDB, Qdrant local mode, pgvector, FAISS-flat and DuckDB VSS at under 10k vectors was found; the statements about them are directional.
- The 3.55 ms sqlite-vec figure does not state its vector dimension in the digest read.

## 6. Hybrid fusion

### Takeaway
Keep reciprocal rank fusion with k=60 while there are no labelled queries; it needs no score calibration. Once an in-domain set of 50 or more labelled questions exists, a convex combination of normalised scores with one tuned weight is the better-supported choice. Raise the per-leg candidate count from 20 to 30–50; it is free at this size.

### Cited Findings
- Bruch, Gai and Ingber: a convex combination of lexical and semantic scores outperformed RRF in NDCG in- and out-of-domain; RRF is sensitive to its parameters and a tuned RRF generalises poorly; the convex weight can be tuned with a small set of examples; the choice of score normalisation matters little (pre-2025) — [An Analysis of Fusion Functions for Hybrid Retrieval](https://arxiv.org/abs/2210.11934)
- Anthropic: embeddings plus BM25 beat embeddings alone; contextual embeddings cut top-20 retrieval failure by 35% (5.7% to 3.7%), adding contextual BM25 made it 49% (to 2.9%); passing 20 chunks to the model beat 10 or 5 (pre-2025) — [Anthropic contextual retrieval](https://www.anthropic.com/news/contextual-retrieval)
- bge-m3 on MIRACL (monolingual, nDCG@10 average): dense 69.2, sparse 53.9, dense+sparse 70.4, all three modes 71.5 (pre-2025) — [BGE-M3 paper](https://arxiv.org/html/2402.03216v4)
- bge-m3 on MKQA (cross-lingual, Recall@100 average): dense 75.1, dense+sparse 75.3; the lexical leg adds almost nothing across languages (pre-2025) — [BGE-M3 paper](https://arxiv.org/html/2402.03216v4)
- BAAI recommends hybrid retrieval followed by reranking as the pipeline for bge-m3 — [BGE-M3 card](https://huggingface.co/BAAI/bge-m3)

### Inferences
- Typical hybrid gain on same-language text is one to a few points of nDCG, larger on exact-term queries (callout names, weapon names, grenade names). For this domain the lexical leg matters mostly for those exact terms, which is why the alias table in section 3 is worth more than a fusion change.
- Fusion weight should depend on query language if the lexical query is not in English: for an untranslated Polish query the sparse ranking is noise and RRF gives it equal weight. With the English-query convention this goes away.
- With no reranker, the fused top 4–6 go to the model; with a reranker, fuse to about 20 and rerank to 4–6. A 16k context cannot afford Anthropic's top-20 (about 4k tokens of cards) on top of match evidence.

### Gaps
- No fusion study on corpora of a few thousand short passages was found; the cited analyses use BEIR-scale collections. The exact tables of the Bruch paper were not opened.

## 7. Chunking and enrichment for short cards

### Takeaway
One card is already one chunk; the only enrichment that earns its place is a deterministic header built from front matter (map, side, topic, aliases) added to both the embedded text and the FTS index. LLM-written context, late chunking, parent-document retrieval and multi-vector indexes solve problems that single-idea cards do not have.

### Cited Findings
- Anthropic's contextual retrieval prepends 50–100 tokens of generated context to each chunk before embedding and BM25 indexing, with the gains listed in section 6 (pre-2025) — [Anthropic contextual retrieval](https://www.anthropic.com/news/contextual-retrieval)
- A finance RAG study found header-aware markdown chunking worth 5–10% accuracy over fixed splits when no document context is added, and found per-chunk LLM summaries less effective than document-level metadata (search summary) — [Snowflake engineering blog](https://www.snowflake.com/en/engineering-blog/impact-retrieval-chunking-finance-rag/)
- Late chunking embeds the whole document and pools per chunk afterwards; in Jina's repository benchmark with 256-token chunks SciFact moved from 64.20 to 66.10 nDCG@10 (pre-2025; search summary) — [late-chunking repository](https://github.com/jina-ai/late-chunking), [late chunking paper](https://arxiv.org/html/2409.04701v3)
- A 2026 taxonomy paper notes earlier chunking studies did not control for chunk size and sets out to test how much of the reported gain is chunk size (search summary) — [arXiv 2602.16974](https://arxiv.org/html/2602.16974v1)
- Multi-vector retrieval adds about one point over dense in bge-m3's own tables (MIRACL 70.5 against 69.2; MKQA 75.3 against 75.1) (pre-2025) — [BGE-M3 paper](https://arxiv.org/html/2402.03216v4)
- jina-embeddings-v4 offers 128-dimension per-token multi-vectors but is under a research licence — [jina-v4 card](https://huggingface.co/jinaai/jina-embeddings-v4)
- EmbeddingGemma's document prompt has an explicit title slot (`title: … | text: …`) — [EmbeddingGemma card](https://huggingface.co/google/embeddinggemma-300m)

### Inferences
- Deterministic header, for example `Ancient · CT · retake · aliases: … | {title}\n{text}`, gives the embedder and BM25 the context that Anthropic generates with an LLM, at zero model cost and with no hallucination risk. Today the index embeds `title\ntext` only, so a card that never names its map in the body is invisible to map words in the query.
- Late chunking is a no-op here by construction: it pools context from the surrounding document, and a card has none.
- Parent-document retrieval is unnecessary because the retrieval unit and the reading unit are the same. If a card depends on a sibling, link it explicitly in front matter (`see: K…`) and let the tool return linked cards.
- ColBERT-style indexes cost a vector per token, need a different store, and the GGUF path seen for bge-m3 exposes dense output only; about one point of gain does not pay for that.
- Authoring rules do more than any indexing trick at this size: one idea per card, the canonical callout names in the first sentence, map/side/topic always filled, Polish slang in `aliases`.

### Gaps
- No measurement of deterministic metadata prefixes on short hand-written cards was found; support is indirect (header-aware chunking, document-level metadata).
- A direct comparison of late chunking and contextual retrieval exists ([arXiv 2504.19754](https://arxiv.org/pdf/2504.19754v1.pdf)) but was not opened.

## 8. Query handling with a small local model

### Takeaway
The tool call is the query rewrite: the model already turns the user's message into a search string. Add metadata routing through the tool schema (map from the open match, optional side and topic) and stop there. HyDE, multi-query and step-back each cost an extra generation on the single GPU, and the evidence for them on short domain questions is mixed.

### Cited Findings
- An experimental comparison found HyDE among the better rewriting methods and found that deciding per query whether to rewrite beat both always and never rewriting; it used GPT-4o as the rewriter (search summary) — [Is Agentic RAG worth it?](https://arxiv.org/pdf/2601.07711)
- A March 2026 study of prompt-only single-step rewriting found domain-dependent effects: nDCG@10 fell 9% on FiQA and rose on TREC-COVID (search summary) — [arXiv 2603.13301](https://arxiv.org/html/2603.13301v1)
- A vendor post reports HyDE helping short casual queries against formal documents, on three test queries, and suggests applying it only to queries under about ten words (search summary) — [Elastic Search Labs](https://www.elastic.co/search-labs/es/blog/hyde-semantic-search-elasticsearch)
- A domain study found HyDE's differences from the plain query small and not statistically significant; another paper classes HyDE as an expensive LLM-dependent method (search summaries) — [arXiv 2609.28579](https://arxiv.org/pdf/2609.28579), [arXiv 2609.05637](https://arxiv.org/pdf/2609.05637)
- sqlite-vec and plain SQL both support equality and `IN` filters on metadata for routed search — [sqlite-vec metadata release](https://alexgarcia.xyz/blog/2024/sqlite-vec-metadata-release/index.html)

### Inferences
- Routing by metadata is the high-value, zero-cost step: the application knows the open match's map and the selected player's side per round, so it can fill `map` (and offer `side`, `topic` as optional enum parameters) instead of asking the model to guess. This is a self-query retriever without the extra LLM call.
- Use filters softly: if the filtered search returns fewer than k cards, retry without the side/topic filter. Hard filters on a few hundred cards per map produce empty results.
- The alias table (section 3) is deterministic query expansion and replaces most of what multi-query would add for slang.
- If a rewrite experiment is wanted later, test it on the eval set first; rewriting hurt in one of the two domains measured above.

### Gaps
- No study was found of HyDE or multi-query driven by a 14–26B local model on short questions; all positive results used hosted large models or tiny test sets.

## 9. Alternatives to retrieval at this size

### Takeaway
The whole knowledge base cannot replace retrieval inside a 16k window: at about 200 tokens per card, 300 cards are already about 60k tokens. A short fixed "map primer" in the cached prompt prefix is a reasonable complement. Graph methods are not justified; lineups and other tabular facts belong in a structured tool with exact filters.

### Cited Findings
- Anthropic advises skipping RAG and putting the whole knowledge base in the prompt, with prompt caching, when it is under about 200,000 tokens (about 500 pages) (pre-2025) — [Anthropic contextual retrieval](https://www.anthropic.com/news/contextual-retrieval)
- Cache-augmented generation preloads the knowledge base and its KV cache and reports comparable or better results than RAG for constrained knowledge bases (pre-2025; search summary) — [Don't Do RAG (CAG)](https://arxiv.org/abs/2412.15605)
- llama.cpp server: `cache_prompt` is true by default; `--cache-reuse N` reuses chunks through KV shifting (default 0, off); `--slot-save-path` with `POST /slots/{id}?action=save|restore|erase` persists a slot's cache; `id_slot` pins a request to a slot; `--slot-prompt-similarity` (default 0.10) picks the slot whose prompt matches; `--cache-ram` defaults to 8,192 MiB — [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- Graph RAG evaluations: graph methods often trail plain RAG on real tasks; one benchmark reports +4.5% reasoning depth on multi-hop HotpotQA at 2.3x latency; a systematic study finds GraphRAG better for query-focused summarisation across a corpus and plain RAG better for fine detail (search summaries) — [When to use Graphs in RAG](https://arxiv.org/pdf/2506.05690), [RAG vs. GraphRAG](https://arxiv.org/html/2502.11371v2)
- Indexing cost: reported LightRAG indexing times of 710 s and 1,430 s on benchmark corpora and about 655,000 tokens for MS-GraphRAG on one of them; all graph indexes need LLM extraction passes (search summaries) — [LiteRAG](https://arxiv.org/pdf/2609.10239), [RAGU](https://arxiv.org/pdf/2607.11683)

### Inferences
- Budget arithmetic for a 16k context: system prompt, tool schemas, match findings and the answer leave perhaps 4–6k tokens for knowledge, which is 20–30 cards at most. A whole map file fits only while it is under about 25 cards. Retrieval remains necessary.
- Cheap hybrid: keep a fixed primer per map (callout list, default setups; about 1–1.5k tokens) directly after the system prompt, byte-identical across turns, so llama.cpp's prefix cache reuses it; retrieved cards arrive later as tool results and do not invalidate the prefix. Changing map changes the prefix once.
- GraphRAG, LightRAG and knowledge graphs pay off for multi-hop or corpus-wide synthesis questions over large unstructured text. Hand-written single-idea cards with typed front matter are already the structured form; explicit `see:` links cover the rare multi-hop case.
- Structured retrieval is justified where the data is a table: grenade lineups (map, site, grenade, from-zone, to-zone, throw type), economy thresholds, timings. A SQL or JSON tool with exact filters, keyed on the project's existing zone names, answers "smoke for A main from T spawn on Ancient" more reliably than similarity search, and the row id is the citation.

### Gaps
- No benchmark isolates graph methods on corpora of a few thousand short passages. The CAG paper's tables and context-window limits were not opened.
- Prompt-cache behaviour with Gemma 4's template under `--jinja` (whether tool results reorder the prefix) was not tested.

## 10. Agentic RAG with small local models

### Takeaway
Tool calling works with both families under `llama-server --jinja` on a current build, but Gemma 4 has a trail of template and parser problems (tool calls returned as text, loops), so the retrieval path must not depend on the model choosing to search. Do the first retrieval in application code for knowledge-type questions, allow one or two follow-up searches, and enforce citations in the verifier.

### Cited Findings
- llama.cpp: `--jinja` is on by default; OpenAI-style function calling is supported with native formats and a generic fallback; a tool-capable template may need `--chat-template-file`; `parallel_tool_calls` depends on the template — [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- Gemma 4 under llama.cpp: an open issue reports tool calls returned as plain content; a Hugging Face discussion describes repetition loops when reasoning is re-injected during tool calling and links a corrected template; a community guide treats `--jinja` as required and recommends the 26B over the E4B for tool use; fixes are build-dependent (one report cites merged PR #21326); one Google forum user calls it very unreliable for agentic use (search summaries of user reports) — [llama.cpp issue 22786](https://github.com/ggml-org/llama.cpp/issues/22786), [gemma-4-31B-it discussion 115](https://huggingface.co/google/gemma-4-31B-it/discussions/115), [community gist](https://gist.github.com/daniel-farina/87dc1c394b94e45bb700d27e9ea03193), [Google AI forum thread](https://discuss.ai.google.dev/t/gemma4-how-to-prevent-looping-output-in-thinking/173205)
- Qwen family: one local test found the Qwen3-versus-Qwen2.5 generation a better predictor of tool-calling success than parameter count (run on Ollama); another found degradation tracked quantisation and not the serving engine; llama.cpp has had Qwen3.5-specific tool-call bugs (search summaries) — [7-model tool-calling test](https://dev.to/kuroko1t/what-happens-when-local-llms-fail-at-tool-calling-testing-7-models-with-a-rust-coding-agent-cep), [quantisation and tool calling](https://dev.to/happynood/does-quantization-break-tool-calling-i-measured-it-on-a-4gb-laptop-gpu-bfcl-3-seeds-bootstrap-185l), [llama.cpp issue 20837](https://github.com/ggml-org/llama.cpp/issues/20837)
- When to retrieve: a trained adaptive policy beat always-retrieve and never-retrieve, but the retriever, not the decision, was the main bottleneck (much better with gold passages); a 2026 preprint separates "missed search" from "unnecessary search" using paired forced-search and no-search traces; a survey says adaptive retrieval mainly saves latency and cost (search summaries) — [When to Retrieve](https://arxiv.org/pdf/2404.19705), [When Should LLMs Search?](https://www.alphaxiv.org/abs/2607.05752.md), [Agentic LLMs survey](https://arxiv.org/pdf/2610.13455)

### Inferences
- The costs are asymmetric here: an unnecessary search costs a few milliseconds and about 800 tokens; a missed search produces an uncited or invented tactical claim that the verifier must then reject. That favours always-retrieve for the first hop on knowledge questions (the app calls `search_knowledge` with the user's question and match metadata and injects the result), leaving the model-driven tool for refinements.
- Cap the loop: at most two further searches per answer, each returning at most 4–6 cards, to protect the 16k window and to stop the looping failure reported for Gemma 4.
- Passage format: id first, then the routing metadata, then the text, for example `[K93458] ancient · CT · retake — Title` followed by the body. Short ids at line start are the easiest thing for a small model to copy.
- Citation enforcement belongs in code, which the project already does: accept only ids present in this turn's retrieved set, strip or regenerate otherwise. Do not rely on prompt wording.
- Pin the llama.cpp build and the chat template file used for Gemma 4 in the runbook, and keep a mock-LLM regression test for one tool round trip; the reports show behaviour changes between builds.

### Gaps
- No head-to-head study of forced against model-decided retrieval for 14–26B local models was found. No tool-calling benchmark specific to Gemma 4 26B A4B under llama.cpp was found; the evidence is user reports.

## 11. Resource plan next to a 12.5 GB LLM on a 16 GB card

### Takeaway
Run the embedder as a second `llama-server` process on CPU (`-ngl 0`); a query is one short sequence and indexing is a one-off batch. A reranker, if the eval justifies one, is a third small process. Nothing else needs to be installed; ONNX runtimes are a fallback if llama.cpp CPU speed disappoints.

### Cited Findings
- `--embedding` restricts a llama-server instance to the embedding use case, so chat and embeddings need separate instances (or router mode with `--models-dir`, `--models-preset`, `--models-max`, default 4 loaded models) — [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- `--pooling {none,mean,cls,last,rank}` defaults to the model's own setting; `/v1/embeddings` needs a pooling type other than none; `--embd-normalize` defaults to 2 (Euclidean) — [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md), [llama.cpp embeddings guide](https://mintlify.com/ggml-org/llama.cpp/inference/embeddings)
- CPU-only operation: `--device none` ("don't offload") or `-ngl 0` — [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- Official serving lines: Qwen3 `--embedding --pooling last`; Jina v5 `--embedding --pooling last -ub 32768`; a bge-m3 fine-tune `--pooling cls`; bge-reranker `--reranking -c 2048` — [Qwen3 4B GGUF](https://huggingface.co/Qwen/Qwen3-Embedding-4B-GGUF), [Jina v5 post](https://jina.ai/news/jina-embeddings-v5-text-distilling-4b-quality-into-sub-1b-multilingual-embeddings), [BGE-m3-ko GGUF](https://huggingface.co/CHKH01/BGE-m3-ko-GGUF), [bge-reranker-v2-m3 GGUF](https://huggingface.co/smarttasks/bge-reranker-v2-m3-GGUF)
- Disk and memory scale for a 0.6B model: Q4_K_M 397 MB, Q8_0 640 MB, BF16 1.2 GB — [jina-reranker-v3-GGUF](https://huggingface.co/jinaai/jina-reranker-v3-GGUF)
- Quantisation cost is small for embedders: EmbeddingGemma falls from 61.15 to 60.93 (Q8_0) and 60.62 (Q4_0) — [EmbeddingGemma card](https://huggingface.co/google/embeddinggemma-300m)
- ONNX route: FastEmbed 0.8.0 (23 Mar 2026, Python 3.10+) runs on CPU through ONNX Runtime; its maintainers have published no CPU latency figures and one guide retracted numbers it had cited; a Rust FastEmbed build lists bge-m3 (dense, sparse and ColBERT in one pass) and bge-reranker-v2-m3; `bge-m3-lite` is a CPU-only package for Windows x86_64 with onnxruntime as its only dependency; an int8 export of bge-reranker-v2-m3 is 569 MB against 2.27 GB in fp32 (search summaries) — [FastEmbed benchmark guide](https://markaicode.com/benchmarks/fastembed-production-benchmark-latency/), [fastembed crate README](https://docs.rs/crate/fastembed/5.17.0/source/README.md), [bge-m3-lite](https://pypi.org/project/bge-m3-lite/), [OneBrain card](https://huggingface.co/onebrain-ai/onebrain-rerank-v1)
- ONNX Runtime threading has known issues on Windows according to one project, which serialises `Run()` behind a mutex (search summary) — [fastembed crate README](https://docs.rs/crate/fastembed/5.17.0/source/README.md)

### Inferences
- Commands assembled from the cited flags (verify pooling against the GGUF's metadata on first run):
  - Embedder, CPU: `llama-server -m bge-m3-Q8_0.gguf --embedding --pooling cls -c 1024 -ub 1024 -ngl 0 --port 8081` with `RR_EMBED_URL=http://127.0.0.1:8081/v1`.
  - Qwen3 alternative: `llama-server -m Qwen3-Embedding-0.6B-Q8_0.gguf --embedding --pooling last -ngl 0 --port 8081`, and prefix queries only with `Instruct: Given a question about Counter-Strike 2 tactics, retrieve knowledge cards that answer it\nQuery:`.
  - Reranker, optional: `llama-server -m bge-reranker-v2-m3-Q8_0.gguf --reranking --embedding --pooling rank -c 2048 -ub 2048 -ngl 0 --port 8082`, then `POST /v1/rerank` with `{"query": …, "documents": […], "top_n": 4}`.
- GPU placement is possible but not the default: a Q8 0.6B model plus a small context is well under 1 GB, so the embedder and reranker would fit in the 3.5 GB spare, but the LLM's context and recording both compete for that margin. Start on CPU; move the reranker to GPU only if its CPU latency is the bottleneck.
- Expected latencies are unmeasured in public sources. The quantities to measure on this machine: one query embedding (about 20–40 tokens), a full re-index (about 1M tokens at 5,000 cards), and a 20-pair rerank (about 4–5k tokens). The eval harness should print all three.
- Because cards are short, set a small context (`-c 1024`) for the embedder to keep its memory low; nothing in the corpus approaches 8k tokens.
- sentence-transformers would pull in PyTorch for a job llama.cpp already does; Infinity and text-embeddings-inference are server products aimed at Linux/Docker. Neither is needed.
- Consolidated recommendation: FTS5 Porter index plus alias expansion and an English lexical query; bge-m3 dense on the user's original wording via a CPU llama-server; deterministic metadata header on every card; NumPy matrix for vectors; RRF k=60 with 30–50 candidates per leg; map/side/topic routing through the tool schema; app-side first retrieval; citations enforced by the verifier; a 50–100 question EN/PL eval set to decide the embedder swap and the reranker.
- Not worth adding at 1k–5k cards: 4B/8B embedders, Polish-specific embedders or a Polish lemmatiser (English corpus), any vector database or ANN index, ColBERT or other multi-vector indexes, late chunking, parent-document retrieval, LLM-generated chunk context, HyDE/multi-query/step-back as extra LLM calls, corpus translation, GraphRAG/LightRAG, and a reranker until the eval shows a top-20-to-top-4 gap.

### Gaps
- No measured CPU latency for bge-m3 or a 0.6B reranker under llama.cpp or ONNX Runtime on a desktop CPU was found; all latency statements above are to be measured.
- Windows support of text-embeddings-inference and Infinity was not verified. Whether the Python FastEmbed package (as opposed to the Rust build) ships bge-m3 dense and bge-reranker-v2-m3 was not verified.
- Router mode (one llama-server process hosting chat, embedding and rerank models with per-model device settings) is documented but its behaviour with an embedding-only model beside a chat model was not confirmed.
