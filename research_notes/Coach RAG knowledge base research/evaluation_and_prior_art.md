# Evaluation, maintenance and prior art for a self-hosted CS2 coaching RAG (as of 30 Nov 2026)

*Source quality note: "(abstract only)" means only the arXiv abstract page was read; "(search snippet)" means the claim comes from a search-result summary and the page itself was not opened. Vendor pages describe their own products. Nothing below was tested on the project's hardware.*

## A1. Retrieval metrics for a small corpus, golden-set size and how to build the golden set (EN/PL)

### Takeaway
With a few dozen to a few hundred labelled questions, normal-approximation error bars are unreliable; report hit rate / recall@k / MRR with bootstrap or Wilson/Bayesian intervals and expect roughly ±8 points at n=100. Build the golden set from real, short player phrasing first, and keep it stratified (map, topic, language) so a regression in one slice is visible.

### Cited Findings
- CLT-based error bars "dramatically underestimate" uncertainty for LLM evals with fewer than a few hundred datapoints; the authors recommend alternative frequentist and Bayesian methods and ship a library (`bayes_evals`) (abstract only) — [Bowyer, Aitchison, Ivanova, arXiv 2503.01747](https://arxiv.org/abs/2503.01747)
- A pass-rate eval is a binomial; at about 100 examples the 95% interval is roughly ±8 percentage points, and detecting a 5-point difference at 80% power needs about 253 examples (blog-level source, search snippet) — [dev.to: eval set sizing](https://dev.to/gabrielanhaia/eval-set-sizing-the-statistical-power-math-behind-llm-ab-tests-4gpc); [dev.to: eval set too small](https://dev.to/maya_andersson_dev/the-regression-your-eval-set-is-too-small-to-catch-2nlg)
- For comparing two retrieval configurations, resample queries with replacement (bootstrap) to get a confidence interval on the difference; many public benchmarks only have hundreds of queries and a "+0.5 nDCG" change is often noise (search snippet) — [ZeroEntropy: statistical significance in retrieval evals](https://www.zeroentropy.dev/concepts/statistical-significance/)
- A 2026 RAG study reported 95% intervals from 10,000 bootstrap resamples for Hit@5 differences (search snippet) — [Kucia & Gawlik, arXiv 2609.14579](https://arxiv.org/abs/2609.14579)
- Practitioner sizing for judge validation: start with about 30 examples and add until no new failure modes appear; about 100 labelled examples per failure mode; fewer than 60 total gives intervals too wide to use; keep 30 to 50 examples of each label in dev and test splits — [Hamel Husain, LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- ARES asks for a human-labelled validation set of "at least 50 examples but several hundred examples is ideal"; its example PPI run used 300 annotations to get a 95% interval of [0.547, 0.664] — [ARES repository](https://github.com/stanford-futuredata/ARES)
- A comparable open-source CS2 RAG assistant evaluated on only 38 hand-written questions — [headless-start/cs2-rag-assistant](https://github.com/headless-start/cs2-rag-assistant)
- A fully local government RAG found that fine-tuning the embedder on one domain silently degraded retrieval on another domain, noticed only after a per-domain evaluation set was built; fine-tuning bge-m3 moved recall@10 from 0.663 to 0.850 and MRR from 0.489 to 0.684 (abstract only) — [RAGAL, arXiv 2607.18756](https://arxiv.org/abs/2607.18756)
- Heuristically built query sets leave large semantic regions of a corpus unexercised, so metric reliability is bounded by how the set was built (search snippet) — [arXiv 2604.20763](https://arxiv.org/html/2604.20763)
- Golden sets drift towards questions the corpus already answers; refresh them with production queries (opinion piece, search snippet) — [postsyntax Substack](https://postsyntax.substack.com/p/youre-evaluating-rag-on-questions)
- Ragas lists context precision, context recall, context entities recall, noise sensitivity, response relevancy and faithfulness as its RAG metrics — [Ragas available metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/)

### Inferences
- For a corpus of short cards with stable ids, the cheapest reliable retrieval metrics need no LLM at all: label each question with the set of correct passage ids and compute hit@k, recall@k, MRR and nDCG in plain code. LLM-judged "context precision/recall" adds judge noise on top of the same signal.
- A realistic target for two students: about 150 to 250 questions in total (for example 60% English, 40% Polish), each with 1 to 3 gold passage ids, plus 30 to 50 "no answer in the KB" questions. That gives roughly ±6 to 8 points per language slice, enough to see large regressions but not 2 to 3 point changes; report intervals and never claim a win inside them.
- Each base question should carry 2 to 3 variants (paraphrase, slang/callout nickname, typo, Polish without diacritics, mixed PL/EN such as "jak grać mid na ancient jako CT") so robustness is measured per variant type rather than averaged away.
- Stratify by map, topic and language and report per-slice numbers, following the RAGAL lesson that an aggregate can hide a broken slice.

### Gaps
- No source gives a validated minimum golden-set size for retrieval on a corpus of a few hundred passages; the numbers above are binomial arithmetic and practitioner rules.
- No Polish-specific guidance on slang or typo robustness for retrieval was found.

## A2. Synthetic question generation with a local model versus hand-written questions

### Takeaway
Synthetic questions are acceptable for comparing retriever settings and for coverage, but they are longer, more lexically aligned with the source and more evenly spread than real questions, so they overstate quality and can pick the wrong configuration. Treat synthetic and authentic sets as two separate test suites and never mix their scores.

### Cited Findings
- Authentic student queries averaged 6.8 words against 15.7 for synthetic ones and touched 53 unique sources against 165; configurations that looked best on synthetic data dropped on authentic queries, and optimising on synthetic queries selected a hybrid retriever whose sparse part helped long synthetic questions but not short real ones, at up to 8 times the latency (abstract only) — [Kucia & Gawlik, arXiv 2609.14579](https://arxiv.org/abs/2609.14579)
- Synthetic QA benchmarks ranked RAG systems consistently with human-labelled ones when the retriever configuration varied, but not when the generator varied; suspected causes are task mismatch and stylistic bias towards some generators (abstract only) — [van Elburg et al., arXiv 2508.11758](https://arxiv.org/abs/2508.11758)
- Real queries are shorter and more concise than synthetic ones (search snippet) — [arXiv 2506.10301](https://arxiv.org/pdf/2506.10301v1)
- An audit of synthetic query simulators names three failure modes: questions answerable from model memory, a judge with an unknown error profile, and narrower coverage than configured (search snippet) — [Litmus, NeurIPS 2026](https://neurips.cc/virtual/2026/169226)
- Few-shot generation works with very few seeds: Promptagator prompts an LLM with no more than 8 task examples to generate queries for passages (abstract only) — [Promptagator, arXiv 2209.11755](https://arxiv.org/abs/2209.11755)
- Ragas builds a knowledge graph over documents and synthesises single-hop and multi-hop queries (specific or abstract) with configurable length and style ("web search", "chat"); personas are marked "coming soon" on the page read — [Ragas test data generation](https://docs.ragas.io/en/stable/concepts/test_data_generation/rag/)
- A game RAG benchmark framework draws facts from official sources and question patterns from the player community to keep questions "player-authentic" (abstract only) — [ChronoPlay, arXiv 2510.18455](https://arxiv.org/abs/2510.18455)
- RAGAL used locally generated queries (GenQ) to repair a retrieval regression, showing local generation is viable on modest hardware (abstract only) — [RAGAL, arXiv 2607.18756](https://arxiv.org/abs/2607.18756)

### Inferences
- A workable local recipe: seed the local model with 6 to 8 real player questions per language as few-shot examples, ask for short questions (under 10 words) that do not reuse the card's wording, then filter by (1) round-trip check: the source card must appear in top-k for the generated question under a retriever different from the one being tuned, (2) closed-book check: drop questions the generator answers correctly without the card, (3) human skim of a sample.
- Because the generator here would be from the same model family as the answering model, synthetic sets should only be used for retriever comparisons, in line with arXiv 2508.11758.
- Authentic phrasing for the first golden set can come from the two students' own questions, teammates, and questions logged by the app; these should be written before reading the cards to avoid lexical leakage.

### Gaps
- Promptagator's round-trip consistency filter is recalled from the paper but was not confirmed from the abstract page.
- No evidence was found on how well 12B to 27B local models write natural Polish gamer slang; this needs a manual check.
- Whether Ragas test generation supports Polish prompts was not stated on the page read.

## A3. Answer-level evaluation, frameworks that run with a local judge, and how reliable small judges are

### Takeaway
Most frameworks can be pointed at an OpenAI-compatible local endpoint, but the weak point is structured output and judge accuracy, not connectivity: a 3B judge failed to score half the faithfulness items in the closest comparable project. Local judges in the 27B to 32B class reach human-like agreement in published comparisons only when validated; calibrate on 100 to 300 human labels, report TPR/TNR and kappa, and give the judge references or executable checks.

### Cited Findings
- Ragas: `llm_factory` accepts an OpenAI client with a custom `base_url` (Ollama is the documented example); a different instructor mode is suggested for back ends without `response_format` — [Ragas LLM adapters](https://docs.ragas.io/en/latest/howtos/llm-adapters/)
- Local models often return invalid JSON to Ragas; check model name, base URL and which request fields the server supports (search snippet) — [OneUptime, Aug 2026](https://oneuptime.com/blog/post/2026-08-31-ragas-local-llm-invalid-json/view)
- DeepEval: any model can be wrapped in a `DeepEvalBaseLLM` subclass and passed per metric; small models trigger "Evaluation LLM outputted an invalid JSON", fixed by accepting a `schema` argument and using constrained decoding (`lm-format-enforcer`) or `instructor` — [DeepEval custom LLM guide](https://deepeval.com/guides/guides-using-custom-llms)
- promptfoo: has a `llama` provider for llama.cpp's server, address from `LLAMA_BASE_URL` (default `http://localhost:8080`) — [promptfoo llama.cpp provider](https://www.promptfoo.dev/docs/providers/llama.cpp/)
- promptfoo model-graded assertions include `context-faithfulness`, `context-recall`, `context-relevance`, `answer-relevance`, `factuality`, `llm-rubric`, `g-eval`; the grader is overridden via `--grader`, `defaultTest.options.provider` or per assertion, including an OpenAI-compatible local endpoint with `apiBaseUrl`. The default grader is picked from whatever hosted credentials are in the environment, so it must be overridden to stay local; `answer-relevance` can also need an embeddings provider — [promptfoo model-graded docs](https://www.promptfoo.dev/docs/configuration/expected-outputs/model-graded/)
- promptfoo is reported to be part of OpenAI now while remaining open source (third-party claim, search snippet) — [ZenML blog](https://www.zenml.io/blog/deepeval-alternatives)
- TruLens has a dedicated Ollama provider with a configurable base URL and an older LiteLLM route (search snippet) — [TruLens Ollama provider](https://www.trulens.org/reference/trulens/providers/ollama/provider/)
- Phoenix and TruLens reach local models through LiteLLM/Ollama adapters (secondary source, search snippet) — [vdf.ai framework comparison](https://vdf.ai/blog/llm-evaluation-tools/)
- MLflow documents an OpenAI-compatible route for local Ollama tracing; a local endpoint for its judges was not confirmed (search snippet) — [MLflow Ollama tracing](https://mlflow.org/docs/latest/genai/tracing/integrations/listing/ollama)
- ARES trains classifier judges on synthetic data and corrects them with prediction-powered inference; it supports local vLLM but needs over 100 GB disk and a large GPU (an A100 worked; 16 GB V100-class cards ran out of memory in the author's Dec 2023 tests) — [ARES repository](https://github.com/stanford-futuredata/ARES)
- RAGChecker gives claim-level retriever metrics (claim recall, context precision) and generator metrics (context utilisation, noise sensitivity, hallucination, self-knowledge, faithfulness) but requires a ground-truth answer per query; its examples use Bedrock-hosted models and defer setup to RefChecker — [RAGChecker repository](https://github.com/amazon-science/RAGChecker)
- In the comparable CS2 RAG project, a Qwen2.5-3B judge scored only 19 of 38 questions for faithfulness and 35 of 38 for answer relevancy; the author advises re-judging cached generations with a larger judge — [headless-start/cs2-rag-assistant](https://github.com/headless-start/cs2-rag-assistant)
- A 54-model study of judges for RAG/agent answer accuracy: 27 reached the top tier, 23 were "human-like" (|z|<1) and 4 "super-consistent"; judge quality is not only a matter of size; correlation alone is insufficient and Cohen's kappa should be used (abstract only) — [Judge's Verdict, arXiv 2510.09738](https://arxiv.org/abs/2510.09738)
- The same study is reported to place gemma-3-27b-it at kappa 0.812 and Qwen2.5-32B at 0.753 (search snippet) — [Judge's Verdict PDF](https://arxiv.org/pdf/2510.09738)
- JudgeArena reports a tuned prompt with gemma-4-31b-it as the best Cohen's kappa and cheapest option, with kappa values still far from 1.0 because of annotation noise (search snippet) — [JudgeArena, arXiv 2608.02620](https://arxiv.org/pdf/2608.02620)
- Giving the judge a human-written reference improved agreement for every judge tested; Qwen 2.5 7B with a reference can beat a larger model without one (search snippet) — [No Free Labels, arXiv 2503.05061](https://arxiv.org/html/2503.05061v2)
- A small study of Qwen-2.5 and Gemma-2-9B judges: adding a reference raised kappa from 0.34 to 0.77 and from 0.53 to 0.78; only 40 items and one annotator (search snippet) — [llm-judge-cultural-eval](https://github.com/noran-mohamed/llm-judge-cultural-eval)
- RAGAL treats its local judge as "a second opinion, not an oracle": a human audit found about 76% of its verdicts sound and one secondary verdict field had degenerated to always-true (search snippet of the paper) — [RAGAL, arXiv 2607.18756](https://arxiv.org/pdf/2607.18756)
- In a deployed game coach, experts agreed with each other at kappa 0.69 on correctness, and the automated judge matched expert labels on 85.7% of held-out turns only when executable checks were included; the judge shared the generator's model, which the authors list as a limitation — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- Judge calibration procedure: one domain expert, binary pass/fail with written critiques rather than 1 to 5 scales, report true-positive and true-negative rate separately (raw agreement misleads when failures are rare), split labels into few-shot (10 to 20%), dev and frozen test sets — [Hamel Husain](https://hamel.dev/blog/posts/llm-judge/)
- For low-resource languages the judge must suit the language, and granular claim decomposition aligned best with humans (search snippet) — [LoResLM 2026 paper](https://aclanthology.org/2026.loreslm-1.15.pdf)
- Citation quality can be measured automatically as citation recall and precision; even the best 2023 systems lacked complete citation support about half the time on ELI5 (abstract only) — [ALCE, arXiv 2305.14627](https://arxiv.org/abs/2305.14627)
- Abstention: smaller models (Mistral, Gemma 2) often hallucinate or abstain even when context is sufficient, larger ones answer wrongly instead of abstaining when it is not; selective generation raised the share of correct answers by 2 to 10% (abstract only) — [Sufficient Context, arXiv 2411.06037](https://arxiv.org/abs/2411.06037)
- Few-shot human-annotated hallucination examples in the judge prompt raise agreement; the best judge reported was a hosted model at 84% balanced accuracy, and human annotators themselves disagreed (search snippet; hosted, so not usable here) — [FaithJudge, arXiv 2505.04847](https://arxiv.org/html/2505.04847v2)

### Inferences
- Since the answer format already forces [K..]/finding citations and a code verifier checks numbers, the cheapest answer-level metrics are deterministic: citation validity (cited id exists and was retrieved), citation recall (share of sentences with a citation), abstention accuracy on the "no answer" slice, and language match. Only "is this sentence supported by the cited card" needs a judge.
- That one judged question is narrow (claim plus one short card, yes/no), which is the setting where small judges and NLI models do best; avoid broad 1 to 5 rubric scores.
- A thin custom harness (pytest plus an OpenAI-compatible client with a JSON schema/grammar) or promptfoo with an explicit local grader is lower risk than adopting Ragas/DeepEval wholesale; ARES does not fit a 16 GB card and RAGChecker needs reference answers for every question.
- Use a judge from a different model family than the generator where VRAM allows, or at least validate it on human labels, because TactiNavi flags shared generator/judge as a limitation.
- Calibration plan: the two students label the same 100 to 150 answer sentences independently (supported / not supported / no citation), measure their own kappa first, resolve disagreements, then accept the judge only if TPR and TNR on a frozen test split are both acceptable (for example at least 0.8); re-check after any model or prompt change.

### Gaps
- Telemetry: Ragas, DeepEval and promptfoo are believed to send anonymous usage telemetry by default with environment-variable opt-outs; this was not verified in this pass and should be checked before use under the no-hosted-service rule.
- Whether RefChecker (behind RAGChecker) accepts a llama.cpp endpoint was not confirmed.
- No published agreement figures were found for Gemma 4 26B specifically, or for any local judge on Polish groundedness.
- Phoenix's and MLflow's exact local-judge configuration were not confirmed from official docs.
- The parameter count of RAGAL's CPU judge was garbled in the tool output and is not reported here.

## A4. Offline NLI and claim-level checkers, and Polish support

### Takeaway
Two offline options state Polish support: LettuceDetect's EuroBERT models (span-level, trained on machine-translated RAGTruth) and multilingual mDeBERTa NLI (Polish in the fine-tuning data, also machine-translated). MiniCheck/Bespoke-MiniCheck are the strongest English claim checkers; HHEM's open model is English-only and its multilingual version is a hosted product.

### Cited Findings
- LettuceDetect multilingual: EuroBERT 210M and 610M models per language for Chinese, French, German, Italian, Spanish and Polish; Polish F1 73.05 (610M) and 66.46 (210M) against 59.27 for a few-shot GPT-4.1-mini baseline; MIT licence; `pip install lettucedetect`; inputs up to 4,096 tokens in training — [LettuceDetect EuroBERT page](https://krlabsorg.github.io/LettuceDetect/EUROBERT)
- Caveats from the same page: training and test data were machine-translated from English RAGTruth with gemma-3-27b-it, and only German had a 300-example manual validation — [LettuceDetect EuroBERT page](https://krlabsorg.github.io/LettuceDetect/EUROBERT)
- mDeBERTa-v3-base-xnli-multilingual-nli-2mil7: 0.3B parameters, MIT, fine-tuned on 27 languages including `pl`; no Polish accuracy is reported (English XNLI 0.871); the author warns that machine-translated training data lowers quality for NLI — [Hugging Face model card](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7)
- MiniCheck (Flan-T5, 770M) reaches GPT-4-level accuracy on grounding-document fact-checking and beats AlignScore by 4 to 10 points absolute; evaluation is on English benchmarks — [MiniCheck, arXiv 2404.10774](https://arxiv.org/abs/2404.10774v2)
- Bespoke-MiniCheck: 7B parameters, 4.7 GB on Ollama, 32K context, input "Document: … Claim: …" returning Yes/No, multi-sentence claims should be split first; language support and licence are not stated on the page — [Ollama: bespoke-minicheck](https://ollama.com/library/bespoke-minicheck)
- HHEM-2.1-Open supports English only; HHEM-2.3 (Vectara's commercial model) covers 11 languages (search snippet) — [Vectara: commercial vs open source](https://www.vectara.com/blog/hallucination-detection-commercial-vs-open-source-a-deep-dive); [HHEM model card](https://huggingface.co/vectara/hallucination_evaluation_model)
- Turkish and other language-specific LettuceDetect variants exist, indicating the translate-RAGTruth recipe is reproducible for a new language (search snippet) — [Turk-LettuceDetect, arXiv 2509.17671](https://arxiv.org/abs/2509.17671)

### Inferences
- Likely set-up for this project: cards are short and probably English-first, answers may be Polish. Three offline routes: (a) LettuceDetect-pl on Polish answer plus card text; (b) mDeBERTa NLI on (card, claim) pairs, which tolerates cross-lingual pairs in principle; (c) translate each Polish claim to English with the local model and run MiniCheck. None has published accuracy on Polish gaming text, so each needs the same human-labelled check as the LLM judge.
- All of these are small enough to run on CPU or beside the main model, so they can run on every answer in the app (not just in evaluation) as a second gate after the numeric verifier.
- These checkers verify support against the cited text only; they cannot tell that the card itself is wrong or outdated.

### Gaps
- No evaluation of MiniCheck, Bespoke-MiniCheck or AlignScore on Polish was found.
- Bespoke-MiniCheck's licence (believed to be non-commercial) was not confirmed; relevant if the project is ever commercialised.
- AlignScore's language coverage was not checked directly.
- No Polish-native (non-translated) hallucination benchmark was found.

## A5. Failure modes specific to coaching knowledge and mitigation patterns

### Takeaway
The best-documented pattern is to make applicability explicit: each knowledge unit declares the game version and conditions under which it holds, conditions evaluate to true/false/unknown, and "unknown" triggers a question rather than a guess. Similarity search cannot tell old from new advice, so version/validity metadata, review status and retrieval-time filtering are needed.

### Cited Findings
- In a deployed LLM game coach, versioned "strategy packages" (strategy, evidence, prerequisites, counter-examples, when to apply or abandon) reached 82.0% correctness against 57.9% for atomic facts; misapplication on changed player state was 10.4% for packages against 18.1% for a prose guide (p = 0.062, suggestive only), and removing conditional rules raised violations to 21.5% — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- In that system each condition evaluates to true, false or unknown; unknown triggers more retrieval or a clarifying question; packages declare the game versions they apply to and each session snapshot carries the version; every reply writes a decision trace linking claims to evidence and condition outcomes — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- Most apparent fixes were noise: an unchanged rerun recovered 38.4% of failing turns; only 1 of 15 shipped revision units passed release checks retrospectively, and one improved in-scope correctness by 25.0 points while cutting out-of-scope correctness by 20.8 — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- Plain RAG reached 58% accuracy on a versioned-document benchmark against 90% for a version-aware method (search snippet) — [VersionRAG, arXiv 2510.08109](https://arxiv.org/pdf/2510.08109)
- Two versions of a policy (30 versus 60 days) score almost identically under similarity search, so the retriever cannot choose between them (search snippet) — [arXiv 2604.20598](https://arxiv.org/pdf/2604.20598)
- Practitioner metadata recommendations: stable document identity, revision state, effective-from and effective-to dates, source version, ingestion time, content hash; filter superseded revisions from current-state answers but keep history (vendor blog, search snippet) — [ZimaSpace](https://shop.zimaspace.com/en-ca/blogs/tech-ai-hub/document-versioning-keeps-rag-answers-current-files)
- Suggested freshness metrics: content age, embedding lag, stale retrieval rate, coverage drift (vendor framework, search snippet) — [Atlan](https://atlan.com/know/llm-knowledge-base-freshness-scoring/)
- CS-specific staleness: a public lineup catalogue (118 lineups, eight maps) shows a review date and the number of tracked game updates since review as a staleness signal; lineups silently break when a crate, wall or skybox boundary changes, with skybox aim references most fragile; new lineups require video evidence before publication — [GISuser article on the CSDB catalogue](https://gisuser.com/2026/09/counter-strikes-grenade-lineups-are-geo-referenced-positions-on-a-fixed-map-here-is-how-118-of-them-are-catalogued-and-why-they-go-stale/)
- Game RAG benchmarks need to model "dual dynamics": content updates and shifting player interest (abstract only) — [ChronoPlay, arXiv 2510.18455](https://arxiv.org/abs/2510.18455)
- Map-pool rules also shift: Leetify reported on 7 Nov 2026 that a Premier veto update means Mirage and Dust II get played less (title only) — [Leetify blog](https://leetify.com/blog/)
- A hackathon team building an esports assistant reported the model inventing stats until structured data was supplied as context (search snippet) — [Devpost: YOE](https://devpost.com/software/yoe)

### Inferences
- Card front-matter worth adding now: `id` (stable), `map`, `side`, `topic`, `status` (draft / reviewed / deprecated), `reviewed_by`, `reviewed_on`, `valid_from_patch` or `game_build_checked`, `supersedes`, `applies_when` (rank band, solo/stack, economy state), `confidence`, `evidence` (demo/video reference).
- Retrieval-time gating: serve only `reviewed` cards by default; if only draft cards match, either abstain or answer with an explicit "unreviewed" label. Because the KB is currently an unreviewed draft, this gate determines what the Coach may say at the showcase.
- Split cards by volatility: fundamentals (trading, crossfires, economy rules) change rarely; map geometry, lineups and callouts change with patches and should carry the patch tag and be re-verified after each map update. Exact lineups should not be generated from text at all unless a card with evidence exists; hallucinated callouts can be caught deterministically by checking every callout name in an answer against the app's own zone list for that map.
- "It depends" cards: write the condition into the card ("if you are solo queue and below X, do A; in a five-stack, do B") and let the agent ask which case applies when the player context is missing, mirroring the true/false/unknown pattern.
- Conflicting cards: lint for two reviewed cards with the same map/side/topic and opposite recommendations; resolve by merging into one conditional card rather than relying on the model to arbitrate.
- The TactiNavi noise result means any KB change should be evaluated against an unchanged rerun baseline (at least two runs per configuration) before claiming improvement.

### Gaps
- No published source describes validity metadata specifically for Counter-Strike coaching text; the field list above is inferred.
- No evidence on how often Ancient or Anubis geometry changed in 2026 was collected in this pass.

## A6. Knowledge base authoring workflow and coverage-gap detection

### Takeaway
Treat the KB like code with a release gate: structured card template, review status, replay of a fixed question set on every change, and a log-driven loop that separates "no content", "content exists but retrieval missed" and "content outdated". Published evidence for specific linting tools is thin; the process evidence comes from one game-coach paper and practitioner write-ups.

### Cited Findings
- Revision loop in a deployed game coach: player doubts, corrections, tool failures and empty retrievals (plus a sample of unflagged turns) trigger review; the failing claim is traced to the first unsupported stage (knowledge, routing or reply); candidate fixes are replayed on matched cases; release requires in-scope gain, no drift on unexposed cases beyond rerun noise, and no out-of-scope loss over three points; releases keep a rollback record — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- In that system reply execution, not knowledge, accounted for 28 of 30 expert-attributed failures, and knowledge and execution edits interacted negatively (−9.6 points), so they must be validated together — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- Its failure diagnosis from player doubts had 86.4% precision and 52.8% recall and rejected 9 of 12 unfounded doubts, so user complaints are a useful but incomplete signal — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- Gap triage: empty retrieved context suggests missing content, weak context suggests a retrieval problem, outdated content is a governance problem; review unanswered and low-relevance questions weekly (vendor blog, search snippet) — [Progress Agentic RAG](https://www.progress.com/blogs/how-to-use-progress-agentic-rag-to-identify-knowledge-gaps)
- Export free-text questions and group them so owners can confirm real gaps (community thread, search snippet) — [Moveworks community](https://community.moveworks.com/ai-assistant-117/seeking-best-practices-for-identifying-knowledge-gaps-in-raw-interactions-2738)
- Research variants: simulate user search until the system can no longer answer to reveal gaps; mine chat logs with LLM agents to build a frequency distribution of gaps (small studies, search snippets) — [arXiv 2312.07796](https://arxiv.org/abs/2312.07796); [QueryQuilt, arXiv 2512.22404](https://arxiv.org/abs/2512.22404v1)
- The comparable CS2 RAG project chunks markdown into roughly 200 to 300 tokens tagged with source file and heading, and shows dense, BM25 and reranker scores per passage in the UI — [headless-start/cs2-rag-assistant](https://github.com/headless-start/cs2-rag-assistant)
- The CSDB lineup catalogue combines evidence-based intake, dated review passes and a published list of coverage gaps — [GISuser article](https://gisuser.com/2026/09/counter-strikes-grenade-lineups-are-geo-referenced-positions-on-a-fixed-map-here-is-how-118-of-them-are-catalogued-and-why-they-go-stale/)
- Error analysis habit: hand-classify failing traces into root causes, add a regression case after each fix, repeat after material changes — [Hamel Husain](https://hamel.dev/blog/posts/llm-judge/)

### Inferences
- CI checks that need no model: front-matter schema validation, unique and never-reused ids, every callout name exists in the app's zone list for the card's map, length limits, no bare numbers without a source, near-duplicate detection by embedding similarity, and no retrieval regression on the golden set beyond the bootstrap interval.
- Stable ids: never renumber; deprecate with `status: deprecated` and `superseded_by` so old answers and logged citations stay resolvable. Keep a per-card change log in git history plus a short `CHANGELOG` entry per KB release tagged with the game build.
- Log every Ask turn with query, language, retrieved ids and scores, whether the answer abstained, and thumbs up/down. Weekly: cluster abstained and low-score queries with the local embedder; label each cluster as missing content, retrieval miss or out of scope; missing-content clusters become card tickets and the queries become new golden-set items.
- Review by "experts" for a two-person team can be a second-person sign-off plus one outside high-rank player for map cards; record the reviewer and date on the card.

### Gaps
- No source was found on prose linters (for example Vale or markdownlint) applied to RAG knowledge cards; that part is general docs-as-code practice, not evidence.
- No published card template for esports coaching knowledge was found other than TactiNavi's package description.

## A7. Combining a player's own history with general knowledge in one answer

### Takeaway
The literature and products converge on keeping user state and world knowledge in separate, typed stores and joining them at answer time: structured player facts decide which general advice applies. No source evaluates this for Counter-Strike.

### Cited Findings
- Personalisation surveys separate explicit user profiles from interaction history and treat large profiles as an external knowledge base retrieved at query time; open problems are memory extraction, storage, updating and fusion (search snippets) — [Survey of Personalization: From RAG to Agent, arXiv 2504.10147](https://arxiv.org/html/2504.10147v1); [Personalization of LLMs survey, arXiv 2411.00027](https://arxiv.org/pdf/2411.00027); [Knowledge-oriented RAG survey, arXiv 2503.10677](https://arxiv.org/pdf/2503.10677)
- QUMem routes rewritten queries to typed memory stores and handles external knowledge separately from user interaction history (search snippet) — [QUMem, arXiv 2608.16168](https://arxiv.org/pdf/2608.16168)
- TactiNavi grounds advice in structured player state (what the player owns, resources) before applying a strategy; unmet conditions produce an alternative that explains the unmet requirement — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- Refrag Coach compares each player stat with a target average for the level the player aims at and builds a training routine from the below-target stats, updating as new matches arrive — [Refrag blog, 8 Jun 2026](https://refrag.gg/blog/what-is-refrag-coach/)
- Players disengaged from a RAG gameplay helper because of unprompted delivery, generic responses and trust deficits; grounded explanations were valued mainly when the player initiated the request (10 participants) (abstract only) — [PEARL, arXiv 2609.13718](https://arxiv.org/abs/2609.13718)

### Inferences
- In this project the "user memory" already exists as findings and RoundStats with ids, and "world knowledge" as [K..] cards. Keeping them as two tools with two citation namespaces lets the verifier apply different rules: numbers only from findings/stats, principles only from cards.
- A good answer shape is observation (cited finding) → principle (cited card, with its condition checked against the player's context) → one concrete next step. If no finding supports the personal part, the answer should say it is general advice.
- Cross-match memory (recurring patterns over several demos) should be derived aggregates with their own ids rather than free-text summaries written by the model, so the verifier can still check them.
- The PEARL result supports a pull model (Ask tab, player-initiated) over proactive tips.

### Gaps
- No evaluation was found of answer quality when mixing personal match evidence with general tactics text in any esports title.
- Benchmarks for personalised guidance exist (for example PRAGMA, arXiv 2609.09664) but were not read.

## B1. Commercial products by late 2026

### Takeaway
The CS2 market is dominated by stats and rule-based mistake detection (Leetify, Refrag Coach, PureSkill.gg, scope.gg) plus newer "AI coach" reviews that rank mistakes and link to replay moments (cs2demo.gg, UpForge). No product found documents free-text tactical Q&A over a map knowledge base, and none publishes how its advice is grounded.

### Cited Findings
- Leetify: its 2026 blog shows rating changes, profile updates, a Post-Match Journal and ten training modes with SCL in Leetify Pro; no post mentions an AI coach, assistant, LLM or chat — [Leetify blog](https://leetify.com/blog/); [SCL training collab](https://leetify.com/blog/scl-training-collab/)
- Refrag Coach (launched Nov 2024): imports Premier and FACEIT match history, tracks four stat groups (general, aim, utility, entry and trades), shows each stat against a target average "derived from players performing at the level you're working toward", and builds a training routine from below-target stats; the June 2026 description mentions no LLM, chat or free-text questions — [Refrag blog, 8 Jun 2026](https://refrag.gg/blog/what-is-refrag-coach/); [launch post](https://refrag.gg/blog/announcing-refrag-coach-the-easiest-way-to-track-analyze-and-practice-for-cs2)
- PureSkill.gg: positions its coach as detecting individual mistakes round by round rather than comparing stats to a benchmark (example: buying a kit with no bomb on the map), reads the demo after the match, and lets users validate flags in a 2D viewer; Pro from $3.75/month (search snippet of vendor pages) — [pureskill.gg](https://pureskill.gg/); [how it works](https://pureskill.gg/how-it-works/)
- cs2demo.gg: an AI coach ranks the mistakes that lost rounds by win-probability cost; each point explains what happened, why and what to do next, and links to the replay moment starting 3 seconds earlier; the model is unnamed ("our strongest AI model" for deep reviews); a separate library holds 1,374 lineups on 18 maps; opponent reports say each point "rests on a count you can check"; plans from $2.99 to $11.99/month with credits; no free-text question feature is described — [cs2demo.gg](https://cs2demo.gg/)
- UpForge: upload a demo for AI coaching on positioning, utility, economy and clutch decisions (search snippet) — [upforge.gg](https://upforge.gg/cs2)
- scope.gg: analytics that surface "hidden mistakes" with a paid add-on; described as post-match review, not live coaching (search snippet; the site returned 403 to direct fetch) — [scope.gg](https://scope.gg/)
- Skybox EDGE: a competitor's comparison credits it with "Tactic-spotter AI", a veto simulator and automatic role identification on team tiers (biased source, search snippet) — [cs2.cam comparison](https://cs2.cam/compare/skybox/article)
- FACEIT: third-party coverage describes Match Insights as match-page analysis from completed match data; no official FACEIT AI coach was found (search snippet) — [ExitLag blog](https://www.exitlag.com/blog/csgo-live-stats/)
- Omnic Forge: computer-vision review of uploaded matches for Valorant, Fortnite, Overwatch 2 and Rocket League (no CS2 listed); M80 adopted it in March 2025; no LLM is mentioned (search snippets) — [forge.omnic.ai](https://forge.omnic.ai/); [Esports Advocate](https://esportsadvocate.net/2025/03/m80-partners-with-omnic-ai/)
- Mobalytics: a stats-based Gamer Performance Index over eight areas from Riot match data plus an Overwolf overlay, not review of uploaded footage (third-party comparisons, search snippets) — [callup.gg comparison](https://callup.gg/compare/callup-vs-mobalytics)
- iTero: an AI draft tool for League of Legends, acquired by GIANTX in July 2024 and reported as free for ranked players in 2026 (search snippets) — [CB Insights](https://www.cbinsights.com/compare/itero-gaming-vs-omnic-1); [hexgate roundup](https://hexgate.app/blog/lol-ai-coach/)
- Trophi.ai: real-time voice coaching and post-session reports from telemetry, mainly sim racing (listing sites, search snippet) — [trophi.ai](https://trophi.ai)

### Inferences
- The grounding pattern that commercial tools do show is "every point links to a moment or a count you can check" (cs2demo.gg, PureSkill.gg). The project's finding ids, clip links and verifier are the same idea made stricter.
- Free-text tactical Q&A about maps with cited, reviewed knowledge appears to be a differentiator rather than a crowded space, but absence of evidence is weak: vendors rarely document internals.
- Products that say "AI" without naming a model most likely call hosted LLMs; a fully local coach is unusual among them.

### Gaps
- No reliable 2026 information was found for SenpAI or for Aim Lab's coaching features.
- scope.gg, Skybox EDGE and FACEIT were not confirmed from their own pages.
- None of the vendors publishes accuracy figures, knowledge sources or grounding methods; independent hands-on reviews were not found (most coverage is affiliate-style).
- Whether any of these products supports Polish was not checked.

## B2. Academic and open-source work, 2023 to 2026

### Takeaway
There is still no peer-reviewed LLM/RAG coaching system for Counter-Strike; the closest work is a deployed LLM coach for another game (TactiNavi), a game RAG benchmark that models patches (ChronoPlay), HCI studies of LLM helpers in games, and a small open-source CS2 RAG assistant. Their shared lessons: make applicability and version explicit, keep traces, expect judge and rerun noise, and let the player initiate help.

### Cited Findings
- TactiNavi (Nov 2026): LLM coach for a commercial open-world strategy game; about three quarters of turns are strategic questions; evaluation on 1,122 logged turns from three two-day periods, 294 expert-annotated (kappa 0.69); self-hosted DeepSeek-V4-Flash as generator and judge; median reply latency 2.07 s; lessons: treat applicability as a first-class object, keep cheap but sufficient traces, build the null model (unchanged rerun) into release decisions, ship dependent knowledge and rule changes together — [TactiNavi, arXiv 2611.04772](https://arxiv.org/html/2611.04772)
- ChronoPlay (Oct 2025): framework for continuously regenerated game RAG benchmarks across three games, combining official sources (correctness) with community sources (authentic question patterns) and updating as content and player interest change; companion dataset has 4,192 chunks from wikis and patch notes covering mechanics, technical support, lore and comparisons (abstract and dataset card snippet) — [ChronoPlay, arXiv 2510.18455](https://arxiv.org/abs/2510.18455); [ChronoPlay-QA dataset](https://huggingface.co/datasets/leoner24/ChronoPlay-QA/blob/main/README.md)
- cs2-rag-assistant (open source, MIT): hybrid bge-m3 dense plus BM25 with reciprocal rank fusion and bge-reranker-v2-m3, Qwen2.5-3B-Instruct locally, answers only from numbered passages with inline [n] citations and declines when passages do not cover the question; Ragas scores on 38 questions: context precision 0.93, context recall 0.82, answer relevancy 0.87, faithfulness 0.75 (only 19 of 38 scored by the small judge); corpus origin and size not stated — [headless-start/cs2-rag-assistant](https://github.com/headless-start/cs2-rag-assistant)
- lirenccc/cs2-ai-coach (open source, early stage): offline Windows-first demo review with a rule engine (opening death, untraded death), external replay control, optional keyframes and "evidence / frame ID validation" on structured AI output; no tactics knowledge base, no evaluation, 11 commits — [lirenccc/cs2-ai-coach](https://github.com/lirenccc/cs2-ai-coach)
- sord-dev/cs2-coach: an MCP server for statistical coaching with optional AI via Ollama (search snippet) — [LobeHub listing](https://lobehub.com/mcp/sord-dev-cs2-coach)
- LeagueBot (Feb 2026): voice LLM companion for novice League of Legends players; within-subjects study with 33 novices found lower cognitive challenge, performative challenge and tension; RAG is discussed as adding latency (abstract plus search snippet) — [LeagueBot, arXiv 2602.01213](https://arxiv.org/abs/2602.01213)
- PEARL (Sep 2026): dual-component RAG helper in a learning game retrieving conceptual explanations and peer board states; with 10 participants it caused more frustration than a visualisation baseline and five participants minimised or abandoned it, driven by proactive delivery, generic responses and low trust (abstract only) — [PEARL, arXiv 2609.13718](https://arxiv.org/abs/2609.13718)
- X-Ego (Oct 2025): CS2 dataset and cross-egocentric video representation learning for team-level tactical awareness, built with a demo parser; not an LLM system (search snippet) — [X-Ego, arXiv 2510.19150](https://arxiv.org/html/2510.19150v1)
- Esports commentary generation: evaluation of large vision-language models on commentary for specific moments in multiplayer strategy games (Findings of IJCNLP 2025); Game-MUG dataset for game situation understanding and commentary; newer live-commentary systems DirCast and StreamDuo (titles only) — [Wang & Yoshinaga](https://aclanthology.org/2025.findings-ijcnlp.112/); [Game-MUG, arXiv 2404.19175](https://arxiv.org/pdf/2404.19175); [DirCast, arXiv 2610.31734](https://arxiv.org/pdf/2610.31734); [StreamDuo, arXiv 2611.01120](https://arxiv.org/pdf/2611.01120)
- Strategy play with LLMs: hierarchical expert prompting for TextStarCraft II (title only) — [arXiv 2502.11122](https://arxiv.org/pdf/2502.11122)
- A Leiden thesis built a Dota 2 draft assistant on Llama 3 (search snippet) — [LIACS thesis](https://theses.liacs.nl/pdf/2024-2025-TsirogiannisCChristos.pdf)
- A pre-registered study plans to compare three experienced players and at least three vision-capable models on labelling the intent of Counter-Strike utility lineups (100 stimuli, Krippendorff's alpha thresholds 0.5 and 0.7); no agreement results yet, and two of its four computed fields failed their registered criteria — [Lyu, Zenodo, Oct 2026 (via ScholarBro)](https://mail.scholarbro.com/p/315316-what-a-grenade-is-for-an-annotation-schema-and-a-pre-registered-human)

### Inferences
- The project's design (findings with ids, cited knowledge cards, a code verifier, local model) is close to the direction TactiNavi argues for, and stricter on numbers than any system found; its weakest point relative to that paper is unversioned, unconditional, unreviewed cards.
- Reported numbers from small open-source projects (38 questions, a 3B judge) show what not to rely on: unscored items silently inflate averages.
- Searching for this topic surfaces the owner's own public repository and pull requests among the results; it is not independent prior art.

### Gaps
- No arXiv or ACL paper was found that applies LLMs or RAG to Counter-Strike coaching, demo Q&A or CS commentary specifically.
- LeagueBot's model, data sources and limitations, and ChronoPlay's game names and results, need the full papers.
- Minecraft/wiki-based game QA benchmarks were searched for but not surfaced in this pass.

## B3. Open knowledge bases or datasets of CS tactics text

### Takeaway
No openly licensed corpus of Counter-Strike tactics text was found. What exists is structured gameplay data (ESTA, CSKNOW, newer video datasets) and curated but proprietary web content (callout and lineup sites), so a hand-written, reviewed KB remains the realistic route.

### Cited Findings
- ESTA contains professional CS:GO play sampled every 500 ms; CSKNOW has 123 hours of professional play at 16 Hz for movement learning — [Learning to Move Like Professional Counter-Strike Players, arXiv 2408.13934](https://arxiv.org/pdf/2408.13934)
- A de_dust2 lineup dataset of 69,827 throws from 122 professional ESTA matches with an origin zone / landing zone / grenade type schema exists as a research artefact; human intent labels are not yet collected — [Lyu, Zenodo, Oct 2026 (via ScholarBro)](https://mail.scholarbro.com/p/315316-what-a-grenade-is-for-an-annotation-schema-and-a-pre-registered-human)
- The Esports World Model Dataset includes CS2 map metadata, event streams and per-round, per-player video and state tables (search snippet) — [arXiv 2610.16166](https://arxiv.org/pdf/2610.16166)
- CSDB publishes callout guides (Ancient: 45 positions) and a lineup catalogue that is evidence-checked; no licence or export was shown in results — [csdb.gg Ancient](https://csdb.gg/maps/ancient/); [csdb.gg maps](https://csdb.gg/maps/)
- cs2demo.gg maintains a proprietary library of 1,374 lineups on 18 maps — [cs2demo.gg](https://cs2demo.gg/)
- The open-source CS2 RAG assistant ships a small curated markdown corpus (`data/corpus`) under MIT, with origin and size unstated — [headless-start/cs2-rag-assistant](https://github.com/headless-start/cs2-rag-assistant)
- For other games, ChronoPlay-QA offers wiki and patch-note chunks with player-style questions — [ChronoPlay-QA dataset](https://huggingface.co/datasets/leoner24/ChronoPlay-QA/blob/main/README.md)

### Inferences
- Third-party callout and lineup sites can be used by the authors as reference while writing and reviewing cards, but their text should not be copied into the KB without permission; card provenance should record what was consulted.
- The app's own zone polygons and parsed demos are a better source of verifiable map facts than any external text, and can drive the callout lint proposed in A5/A6.
- The cs2-rag-assistant corpus is worth inspecting for scope and card granularity, but its accuracy is unreviewed.

### Gaps
- Licences of CSDB, CSKNOW and the Zenodo lineup dataset were not checked.
- No Polish-language CS tactics corpus or glossary of Polish callout slang was found.
