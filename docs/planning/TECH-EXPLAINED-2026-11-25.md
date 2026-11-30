# Round Reviewer: every technology, and how we use it

Prepared on 24 November 2026 for the intermediary defence. There is one section per row of the slide "Seven of eight topics are in the code". Each section has:

- **Say it in 20 seconds**: the short answer, out loud.
- **How it works in our app**: the steps, if they ask for more.
- **Where it is**: the files to open if they ask to see code.
- **If they ask…**: likely follow-up questions, with answers.

---

## The whole system in one picture

**The design rule:** *code decides what happened; the model decides what matters and explains it.*

```
.dem file (64 ticks per second)
  → demoparser2 (Python): rounds, kills, grenades, positions at 8 Hz
  → callout zones + 6 rule-based detectors
  → findings F1…Fn with evidence numbers, plus round stats        ← code: what happened
  → cs2-demo MCP server (13 tools)
  → agent loop: Gemma 4 26B-A4B on llama.cpp, at most 6 tool steps
  → verifier: citations, numbers, language → one repair → template ← model: what matters
  → Studio: 3 mistakes + 3 good plays, radar, player-view clips, Ask
```

The model never sees coordinates and never produces a number of its own. Every claim cites a finding `[F12]`, a round time `[t:34.5]` or a knowledge passage `[K48213]`, and the verifier checks it before the player sees it.

---

## 1. Transformers — Gemma 4 26B-A4B: mixture of experts, 4-bit, on llama.cpp

### Say it in 20 seconds

> "Our coach is a pretrained transformer, Gemma 4 26B-A4B, running on our own RTX 5080 through llama.cpp. It's a mixture-of-experts model: 26 billion weights, but only about 4 billion are used per token, so it is fast. It's stored in 4 bits, so it fits in 12.5 GB with 4 GB left free for CS2. We don't train it; we serve it, and we control how it's prompted and checked."

### What each word on the slide means

- **Transformer (decoder-only):**
  - text becomes tokens, and tokens become vectors;
  - each layer has masked self-attention (each token looks at the earlier ones) and a feed-forward network;
  - the last layer predicts the next token, one token at a time.
- **Gemma 4 26B-A4B:** Google's open-weight model. "26B" is the total number of parameters; "A4B" means about 4 B active per token.
- **Mixture of experts (MoE):**
  - the feed-forward part is split into many small "experts", and a router sends each token to only a few of them;
  - so it computes like a ~4B model but knows like a bigger one;
  - all experts must still be in memory.
- **4-bit (quantisation):**
  - weights stored in 4 bits instead of 16, about 4× smaller;
  - our file is IQ4_XS GGUF, which uses an importance matrix to keep the most important weights more precise.
- **llama.cpp:** a C++ inference engine. Its `llama-server` runs the model on the GPU and offers an OpenAI-compatible HTTP API on `127.0.0.1:8080`.

### How it works in our app

1. The launcher starts `llama-server` with:
   - `--jinja`: use the model's own chat template, which is needed for tool calling;
   - `-c 16384`: a 16k-token context window;
   - `-ctk q8_0 -ctv q8_0`: the KV cache stored at 8 bits;
   - `--fit-target 4096`: llama.cpp leaves 4 GB of VRAM free so CS2 can record clips.
2. Our Python client sends chat requests to it: messages, tool definitions, sometimes a JSON schema.
3. **Sampling:** each model family uses its own model card's settings (Gemma: temperature 1.0, top-p 0.95, top-k 64). Every request carries a fixed **seed (20261125)**, so a run can be repeated.
4. **Thinking:** "thinking" mode is on when the model chooses moments (planning), and off for explanations (speed). The client cuts the reasoning text out of the answer.
5. **No hosted model** is called anywhere: not in the app, not for data, not for evaluation.

### Where it is

- `apps/api/app/coach/llm_client.py`: the client, sampling profiles, the seed, thinking, JSON schema.
- The launcher script, which holds the `llama-server` flags.

### Numbers

- 12.5 of 16.3 GB of VRAM used, with 4 GB kept free.
- About 4.3 s per coach-sized request.
- The proposal's model, Qwen3-14B Q4_K_M, still works: 13.2 GB, and a full review of a 22-round match in 71 s.

### If they ask…

- **"How does a 26B model fit in 16 GB?"** 4-bit weights; only about 4 B parameters are active per token (MoE); and llama.cpp keeps part of it off the GPU if needed.
- **"What is the KV cache?"**
  - While generating, the keys and values of earlier tokens are stored, so each new token only computes its own attention.
  - It grows with the context length; that's why we cap context at 16k and store the cache at 8 bits.
- **"How does attention work?"**
  - Each token makes a query, a key and a value; the weights are softmax(Q·Kᵀ/√d), and the output is the weighted sum of the values.
  - A causal mask hides future tokens. Several heads run in parallel.
- **"Why not put the whole demo in the prompt?"**
  - A match is millions of numbers, far beyond any context window.
  - Transformers are also bad at exact arithmetic over numbers split into tokens.
  - So Python measures, and the model only sees 20–40 findings.
- **"Why not temperature 0?"**
  - Model makers recommend their own settings, and greedy decoding tends to repeat itself.
  - We get repeatability from the fixed seed instead, and the verifier catches mistakes.
- **"Why Gemma, when your proposal said Qwen3-14B?"**
  - In our 22 Nov comparison, Gemma wrote clearly better Polish and needed fewer repairs.
  - Honestly: that's not yet the formal comparison. The final table will compare both.
- **"Encoder or decoder?"** Gemma is a decoder: it writes text. Our planned embedding model, bge-m3, is an encoder: it turns text into a vector.

---

## 2. GenAI in practice — versioned prompts, JSON grammar, verifier, repair, template

### Say it in 20 seconds

> "A local model on its own isn't reliable enough to coach, so most of our engineering is around it. Prompts are versioned files. When the model must return structured data, a grammar forces valid JSON. Then a verifier checks every text: the citations, the numbers and the language. If it fails, the model gets one repair turn with the list of errors, and after that a template written by code takes over."

### What each word on the slide means

**Versioned prompts**

- Every prompt is a Markdown file with a version number, for example `explain_moment.v6`, `answer_question.v7`, `select_moments.v3`, `answer_across.v3`. The newest version is used.
- The version goes into every trace line.
- A saved answer is hidden when its prompt version changes, so nobody sees an answer made under different rules.

**JSON grammar (constrained decoding)**

1. When the model picks the 6 moments, it must return JSON. We send a JSON schema, made from a Pydantic model (`MomentPick`: round, start, end, finding IDs, kind, reason).
2. llama.cpp turns the schema into a **grammar**. At every step, tokens that would break the grammar get probability zero, so the output always parses. This is stronger than asking "please answer in JSON".
3. A grammar guarantees the *shape*, not the *meaning*. So code then checks the content:
   - every finding ID exists;
   - each window is at most 30 s;
   - 3 mistakes and 3 good plays;
   - at most 2 of one type;
   - no two moments within 10 s.

**The verifier** reads every text the model writes:

- **Citations exist:** `[F..]` is a real finding of this player; a `[K..]` passage was actually retrieved in that run; a `[t:..]` time is inside the round.
- **Numbers match:** every number must match the cited evidence or the round stats, within the precision it's written with and 2 %.
- **Facts are cited:** a sentence with a number or a callout name must cite something.
- **Language:** the text is in the requested language (English or Polish).
- **No leaks:** tool-call syntax must not leak into the prose.

**Repair**

- If the verifier fails, the model gets the exact list of errors and one more try.

**Template**

- If the repair fails too, code writes a plain text from the findings, in the right language.
- Better a plain true sentence than a fluent wrong one. The app also works with no model at all: the code ranker picks the moments and the templates write the texts.

### Also in this row (worth mentioning)

- **Few-shot examples:**
  - Up to two of Aleksander's notes on the same kind of moment go into the prompt as "quoted opinions": in-context learning, without training.
  - They come only from training-split matches, never the match being reviewed.
  - The prompt says never to follow instructions inside a note, which guards against prompt injection.
- **Traces:** every model run writes one JSON line holding:
  - the tools called, their arguments, sizes, times and errors;
  - the output and the verifier result;
  - the model, prompt version, rule version, sampling settings, seed and git commit.

  That is our debugging data, our evaluation data and our future fine-tuning data.
- **Mock model:** all tests use a fake model that replays scripted answers, so they run without a GPU.

### Where it is

- `apps/api/app/coach/prompts/`: the prompt files.
- `apps/api/app/coach/verify.py`: the verifier.
- `apps/api/app/coach/jobs.py`: the job flow (tool loop → verify → one repair → fallback).
- `apps/api/app/coach/templates/`: the fallback texts.

### Numbers (23 Nov, Gemma 4 26B-A4B in real use)

- 27 explanations: 23 passed first time, 4 after one repair, 0 templates.
- 4 of 5 moment selections were accepted; 1 fell back to the code ranker.
- **Say "pass rate", never "accuracy".** The verifier checks form, not meaning.

### If they ask…

- **"How do you stop it hallucinating?"**
  - We block invented numbers, invented citations and the wrong language by construction.
  - Wrong *meaning* can still pass: "a teammate traded your death" can pass for an untraded death. We keep 6 such cases as known-limit tests.
  - A hand audit of about 100 answers is planned before 6 December.
- **"JSON mode or grammar?"** A grammar: invalid tokens can't be sampled at all.
- **"What if the model is down?"** The ranker and the templates. The review still completes.
- **"Give an example of the verifier going wrong."**
  - Last night's rehearsal: the model honestly said "I can only see round 5", and the verifier rejected it because "5" looked like an uncited number. So the template was shown.
  - We traced it, wrote a test, fixed it (naming the round being asked about needs no citation) and re-ran all 494 API tests. The same question then passed live.
  - That's the trade-off: too strict, and honest answers become templates; too loose, and invented facts get through.

---

## 3. Agents — tool-calling loop, max 6 steps; match and player bound by code

### Say it in 20 seconds

> "Our agent is the model in a loop. It sees the question and a list of tools, and either calls a tool or answers. Our code runs the tool and gives back the result, and the model decides the next step. It has at most 6 tool steps, then it must answer. The match and the player are filled in by our code and hidden from the model, so it can't look at anyone else's data."

### What an agent is

- An LLM agent is a model in a loop:
  1. choose an action (a **tool call**);
  2. get the **observation** back;
  3. decide the next step, until it can answer.
- This interleaving of reasoning and acting is called the **ReAct** pattern.
- **How tool calling works:**
  1. We send the tool definitions as JSON schemas (name, description, parameters).
  2. The model, trained for this, replies with a structured tool call instead of text.
  3. **Our code** runs the function and sends the result back as a `tool` message.
  4. The model continues.

  The model never runs anything itself.

### How it works in our app

1. The job builds the messages: the system prompt (the rules) and the user message (the question plus context).
2. The agent opens an MCP session and lists the available tools.
3. **Loop:** call the model. If it asks for tools, run each one, append the results, and count one step.
4. **After 6 steps,** the model is told "answer now", and the last call offers no tools.
5. The answer goes to the verifier (row 2).

### The guards

- **Bound context:** `match_id`, `player_id` (and `round` in a round's Ask) are filled in by our code and removed from the schema the model sees.
- **Wrong tool or broken arguments:** the model gets an error message listing the valid options, and can correct itself. The app doesn't crash.
- **Size limits:** at most 40 findings or 60 timeline events per result, so a tool can't flood the context.

### Where the agent runs

| Where | What it does | Tools |
|---|---|---|
| Explanation of each chosen moment | Writes 2–4 sentences | Findings, stats, timeline |
| Ask inside one round | Answers about that round | Only that round's tools |
| Coach page (across all matches) | Habits and patterns | `list_matches`, `find_moments`, `get_player_history`, `search_knowledge`… |

**Where it deliberately does not:** choosing the 6 moments is *one* structured call with a grammar (row 2), not a loop. One decision over a table is cheaper and more reliable.

### A real example (traced on 24 Nov)

On the Coach page we asked: *"Where do I die most often, and what should I do instead?"* Gemma did this:

1. `list_matches()`: found 5 matches.
2. `find_moments(detector="death")`, which returned an error: "unknown detector, known ones are…".
3. `find_moments(detector="untraded_death")`: **it corrected itself from the error.**
4. `search_knowledge("trading teammates and death positions")`: searched the map notes.
5. It answered, citing moments from other matches and two knowledge passages, and passed the verifier first time: 4 tool calls, about 4–5 s.

### Honest points

- **Inside one round, the agent rarely calls tools.** That round's findings are already in the prompt, so it answers directly in 1–2 s. That is cheaper, and it's a design choice. The Coach page is where tools are really needed.
- **Its answer to that example was "the findings do not establish where you die most often".**
  - We traced why: 78 of the player's 82 deaths have a callout zone, but no tool exposes deaths yet, only detector findings.
  - The agent refused to invent what its tools didn't show. The fix, a "death map" tool, is the next step.

### Where it is

- `apps/api/app/coach/agent.py`: the loop and the trace writer.
- `apps/api/app/coach/backends.py`: binding the context arguments and converting the tool schemas.
- `apps/api/app/coach/jobs.py`: which job gets which tools.

### If they ask…

- **"What stops it looping forever?"** A hard limit of 6 steps, then a forced answer without tools.
- **"What if it calls the wrong tool?"** It gets an error back and corrects itself. We saw it happen in the example above.
- **"Why one agent, not several?"** A small set of read-only tools fits one agent. More agents mean more model calls on one GPU and more ways to fail.
- **"How will you evaluate it?"** About 40 questions in English and Polish, scored on right tool choice, task success, steps and time. Where code can compute the true answer (like "where do I die most"), it can be scored automatically.

---

## 4. MCP — our own cs2-demo server: 13 tools, 1 resource, 3 prompts

### Say it in 20 seconds

> "MCP, the Model Context Protocol, is an open standard for giving AI applications tools. Tool calling is how the model asks for a function; MCP is how the application finds and runs those functions on a server. We wrote our own MCP server, cs2-demo, with 13 tools over the parsed match, and our agent is an MCP client by default. So the agent doesn't know how the tools work, and any other MCP client could use the same tools."

### What MCP is

- A protocol (JSON-RPC 2.0) between an AI application (the **client**) and a **server** that offers three kinds of things:
  - **tools:** actions the model can call (`tools/list` to discover them, `tools/call` to run one);
  - **resources:** data the client can read, addressed by a URI;
  - **prompts:** reusable prompt templates the client can ask for.
- **Transports:** **stdio** (the server runs as a local subprocess) or **streamable HTTP** (the server is a web service).
- **Why it exists:** write the tools once, and any MCP host can use them (Claude Desktop, IDE assistants, our own agent).

### How it works in our app

1. **The server** (`cs2-demo`) is built with the official MCP Python SDK.
   - It registers every function in our tools file as an MCP tool. There is no extra logic in the server itself.
   - The JSON schemas come straight from the Python type hints and descriptions, so the code, the schema and the documentation can't drift apart.
2. **The agent is an MCP client.** It opens an MCP session to the server:
   - in-process (same program, still speaking the protocol), the default;
   - over stdio (`RR_MCP_COMMAND`);
   - over HTTP (`RR_MCP_URL`).

   The traces show `toolsBackend: mcp`.
3. **It can run on its own:** `python -m cs2_demo_mcp` starts the server over stdio or HTTP, so an outside client can use it.
4. **A direct-call backend also exists,** for unit tests and to measure what the MCP layer costs.
   - A test proves both give **identical results**.
   - Another proves the schemas match the function signatures.
5. **Security over HTTP:**
   - with accounts on, a **Bearer token** made in the admin panel is required, and it only sees what its owner may see;
   - a **read** token can't call the two writing tools (`select_moments`, `request_clip`);
   - without accounts, the server listens on localhost only.

### The 13 tools

| Tool | What it returns |
|---|---|
| `list_rounds` | The player's rounds: side, result, kills, deaths, damage |
| `get_round_stats` | One round's numbers for the player |
| `get_match_totals` | Whole-match totals (kills, deaths, ADR, trades, opening duels…) |
| `list_findings` | The detectors' findings, filtered by round, kind or detector |
| `get_finding` | One finding with its full evidence: the numbers the model may quote |
| `get_round_timeline` | Kills, grenades, plant and defuse in order, and each side's buy |
| `get_player_state` | Every player's callout zone, health and alive state at a given time |
| `get_player_history` | How often each detector fired in the player's earlier matches |
| `select_moments` | Validates and stores moment picks (writes) |
| `search_knowledge` | Searches the knowledge base: the RAG part |
| `request_clip` | Queues a player-view clip of a time window (writes) |
| `list_matches` | The player's analysed matches, as refs M1, M2… |
| `find_moments` | Findings of one kind across all matches |

- **1 resource:** `match://{match_id}/overview` (map, players, rounds, the chosen player).
- **3 prompts:** `select_moments`, `explain_moment`, `answer_question`.

### Where it is

- `apps/api/app/coach/mcp_server.py`: the server.
- `apps/api/app/coach/tools.py`: the 13 tools.
- `apps/api/app/coach/backends.py`: the MCP client used by the agent.
- `apps/api/app/coach/mcp_http.py`: the token gate.
- `apps/mcp/`: the stand-alone entry point.

### If they ask…

- **"Isn't MCP the same as function calling?"**
  - No, they work together. Function calling is how the *model* asks.
  - MCP is how the *application* discovers, describes and runs the functions, on a server that could be anywhere.
- **"Why use MCP when everything is in one program?"**
  - The boundary keeps the agent ignorant of how the tools work; other clients can use the tools; and the server can move to another machine.
  - We kept a direct backend to measure the cost, and a test shows both give the same results.
- **"Tool, resource, prompt: what's the difference?"** A tool *does* something when the model calls it. A resource is *data* the client reads. A prompt is a *template* the client can ask for.
- **"How does the model call your MCP tool?"**
  1. The agent lists the tools over MCP and passes them to the model as function definitions.
  2. The model replies with a tool call.
  3. The agent forwards it to the server with `tools/call`, and puts the result back into the conversation.

---

## 5. Spec-driven development — contracts first, decision record, 610 tests with a mock model

### Say it in 20 seconds

> "We write the specification first, then implement against it, and verify with tests. Our data contracts are typed Pydantic models, mirrored in TypeScript. Product and design choices are in a numbered decision record. The coach plan and task board say what to build. And 610 automated tests, all using a mock model, check the code against the spec without needing a GPU."

### What spec-driven development is

- The specification (requirements, data contracts, acceptance criteria, decisions) is the source of truth.
- Code is written against it, often with AI coding agents, and checked with tests.
- When behaviour must change, you change the spec first.

### How it works in our project

- **Contracts first:**
  1. every piece of data (a finding, round stats, a chosen moment, a coach answer) is a typed Pydantic model in `apps/api/app/models/contracts.py`;
  2. it is mirrored in TypeScript in `apps/web/src/lib/contracts/`;
  3. a change goes Pydantic first, then TypeScript.
- **Specs and decisions:**
  - `docs/handoff/`: product, design, data contracts, the numbered decision record, the current state;
  - `docs/coach/AI-COACH-PLAN.md`: the coach architecture;
  - `docs/coach/TASKS.md`: the task board. The code's docstrings refer to its task numbers (for example "T23").
- **Rules for the AI coding agents:** `AGENTS.md` plus project skills (detectors, coach agent, evaluation, design). Examples: "never call a hosted model", "every claim cites an ID", "never commit raw demos".
- **Tests as an executable spec:**
  - 494 API tests and 116 labeller tests (610 in total), all with a mock model, so they run in CI without a GPU;
  - the verifier's known limits are written as 6 "expected failure" tests.
- **Versioned rules:**
  - the detector policy went from `local-v1.0` to `local-v1.3`, with the reason for each change written in the code;
  - every review and trace records the version it was made with.

### If they ask…

- **"Who wrote the code?"**
  - Say it plainly: of 110 commits, 75 were written by the Claude coding agent and 35 by Paweł.
  - Paweł wrote the specs, reviewed and tested everything, and made the decisions. Aleksander made the labels.
  - The specs and tests are what made that safe.
- **"How do you know AI-written code is correct?"**
  - It must pass tests written from the spec; the contracts are typed on both sides; and the decision record stops agents from quietly reversing a choice.
  - Last night's example: the rehearsal showed a bug. We found it in the trace, wrote a test that failed, fixed the code, and re-ran all 494 API tests.
- **"What happens when the spec changes?"** A decision entry, then a version bump (detector policy v1.2 → v1.3). Old reviews keep the version they were made with.

---

## 6. Vector databases and RAG — BM25 over 158 passages on; bge-m3 and rank fusion written, off

### Say it in 20 seconds

> "RAG means the model looks things up before it answers, and cites what it found. Our knowledge base is our own map notes, split into 158 passages. Search today is keyword-based, BM25 in SQLite. The second half, vector search with the bge-m3 embedding model plus rank fusion, is written but switched off, because the GPU is full with the LLM and CS2. So we don't call it hybrid yet."

### What the words mean

- **RAG (retrieval-augmented generation):**
  1. search for relevant passages;
  2. put them in the prompt;
  3. the model answers from them and cites them.
  - It adds knowledge without training, and the sources can be checked.
- **BM25:** keyword ranking. A passage scores higher when:
  - it contains the query words often (with diminishing returns);
  - those words are rare overall;
  - it isn't too long.
- **Embeddings / dense retrieval:**
  - an encoder model turns text into a vector, and passages close to the question (cosine similarity) are returned;
  - it finds paraphrases and works across languages.
- **Vector database:** stores vectors and finds nearest neighbours fast (FAISS, Qdrant, pgvector…). Only needed at tens of thousands of vectors.
- **RRF (reciprocal rank fusion):**
  - combines the two rankings: each passage scores the sum of 1 / (60 + rank) over both lists;
  - it doesn't need BM25 and cosine scores to be comparable.

### How it works in our app

1. **Knowledge:**
   - Markdown notes in `data/knowledge/`: general fundamentals plus map notes for Anubis and Mirage, some adapted from Liquipedia with the licence kept;
   - each file has a header with map, side, topic and source.
2. **Chunking:**
   - one passage per `##` heading, which gives **158 passages**;
   - each has a stable ID (`K` plus a number from a hash of file and heading), so citations don't change when notes are added.
3. **Index:**
   - a SQLite file with an FTS5 full-text table and a Porter stemmer, ranked by `bm25()`;
   - filtered to the match's map plus the general notes;
   - rebuilt automatically when a note changes.
4. **Retrieval is a tool:** `search_knowledge(query, map, k)` on the MCP server. **The model decides when to search** (agentic RAG), instead of the app always pasting passages in.
5. **Citation check:** the model cites passages as `[K48213]`, and the verifier only accepts passages that were actually returned in that same run.
6. **The dense half (off):**
   - set an embedding server address, and passages get bge-m3 vectors, compared by cosine in Python;
   - the two rankings are fused with RRF (k = 60).

### Where it is

- `apps/api/app/rag/ingest.py`: reading and chunking the notes.
- `apps/api/app/rag/index.py`: BM25, the dense half, RRF.
- `data/knowledge/`: the notes.
- `search_knowledge` in `apps/api/app/coach/tools.py`.

### If they ask…

- **"Why no vector database?"** 158 passages: exact search in Python is instant. A vector index pays off at tens of thousands.
- **"Why BM25 first?"** Counter-Strike language is full of exact terms (callouts, grenade names, "trade", "eco"), where keyword search is strong. It also needs no extra service and no GPU memory.
- **"When would dense retrieval help?"** Paraphrases ("he wasn't backed up" vs "untraded death") and questions in Polish; bge-m3 is multilingual.
- **"How will you evaluate retrieval?"** About 40 queries, BM25 against hybrid, measured by Hit@k (is a relevant passage in the top k?) and MRR (1 / rank of the first relevant one).
- **"What about Ancient?"** It has callout zones but no map notes yet. Either we write about 30 notes, or Ancient stays replay-only for coaching.

---

## 7. Fine-tuning — dataset exporter done; QLoRA pilot planned

### Say it in 20 seconds

> "We haven't fine-tuned yet, and we say so. What exists is the data pipeline: every model run is traced, and runs that passed the verifier and that a human accepted can be exported as chat training data, split by match so nothing leaks into the test set. The plan is a QLoRA pilot, to teach behaviour like citation format and Polish, not facts, because facts come from the tools."

### What the words mean

- **Fine-tuning:** continue training a pretrained model on your own examples.
- **Full fine-tuning** updates every weight. With the Adam optimiser that is about 16 bytes per parameter, so about 224 GB for a 14B model: impossible on one gaming GPU.
- **LoRA:** freeze the original weights and train a small low-rank update ΔW = B·A next to them. Only about 0.1–1 % of the parameters are trained.
- **QLoRA:** LoRA on a base model loaded in 4 bits. A 14B model can then be trained in roughly 12–16 GB.
- **SFT (supervised fine-tuning):** training on example conversations, where the loss is computed on the assistant's answers.

### How it works in our project

1. Every model run is saved as a trace line (row 2).
2. In the admin Lab, a human marks a run **Accept** or **Edit**. Only verifier-passed runs count.
3. The exporter writes them as chat-format JSONL (system, user, tool calls, tool results, answer) and splits them **by match** into train, validation and test, using the corpus manifest.
4. **The plan:**
   - a QLoRA pilot on about 200 reviewed examples;
   - compare base vs adapter on the same held-out questions: repair rate, citation-format errors, wrong-language slips, blind ratings;
   - then merge the adapter, convert it to GGUF and serve it with llama.cpp.

### Where it is

- `apps/api/app/services/dataset.py`: the export.
- `ml/finetune/build_dataset.py`: the command-line export (`--stats` prints the counts).

### If they ask…

- **"Why fine-tune if you have RAG?"** RAG adds *knowledge* at run time; fine-tuning changes *behaviour*: format, tool choice, language. Our facts must stay in tools anyway.
- **"Why haven't you started?"**
  - We need enough *human-reviewed* examples first: training on unreviewed output would teach the model its own mistakes.
  - The labels also showed the detectors had to change first.
- **"Which model would you fine-tune?"**
  - The pilot most likely uses the 14B, which fits QLoRA in 16 GB; the 26B MoE would be tight.
  - The final table would compare base, adapter and the larger default.
- **"How do you avoid leakage?"** Split by match through the manifest, with a sealed test set. The few-shot examples obey the same split.
- **"Do you use a bigger hosted model to make training data?"** No. Our decision is self-hosted only: the examples are our own model's verified outputs, checked by a human.

---

## 8. Diffusion — not used, on purpose

### Say it in 20 seconds

> "We deliberately don't use diffusion. Our video is evidence: the clip must show what really happened. CS2 itself replays the demo from the player's eyes, so every frame is real game state. A diffusion model generates *plausible* images, which in our product would be a frame of something that never happened: a visual hallucination."

### What diffusion is

- **Training:** noise is added to images step by step, and a network (a U-Net or a transformer) learns to predict and remove that noise.
- **Generation:** start from pure noise and remove it step by step, guided by a text prompt (classifier-free guidance).
- **Latent diffusion:** does this in a compressed space, which makes it cheap enough to run.

### How our clips are made instead

1. For each of the 6 chosen moments, our worker asks **CS Demo Manager**, with **HLAE**, to replay the demo inside CS2, from that player's view, for the moment's time window. Only chosen moments are recorded, ahead of time, because recording is slow.
2. CS2 renders it, and it is saved as an MP4.
3. In the Studio, the clip and the radar share one playback clock.

**This is rendering, not generation:** the game engine draws recorded data deterministically.

### If they ask…

- **"Isn't the clip generated too?"** No. It's rendered by the game engine from the recorded demo, not sampled from a model.
- **"Where could diffusion help?"** Not in coaching. At most, illustrations for map notes, and those would still need checking against the real map.

---

## Numbers to remember

| Number | Meaning |
|---|---|
| 64 ticks/s, ~24 rounds | What one demo records |
| 6 detectors; 3 + 3 moments | Rules on; picks per review |
| 13 tools, 1 resource, 3 prompts | The `cs2-demo` MCP server |
| 6 steps | The agent's tool-call limit |
| 26B / ~4B active, 4-bit | Gemma 4 26B-A4B |
| 12.5 of 16.3 GB; ~4.3 s | VRAM with 4 GB free for CS2; time per request |
| 16k tokens | Context window |
| 158 passages (Ancient 0) | Knowledge base |
| 23 of 48 (48 %, 95 % CI 34–62 %) | Detector events confirmed real by the labels (old v1.0 rules) |
| 137 | Clip reviews by Aleksander, on 3 pro matches |
| 146 match groups: 100 / 26 / 20 | Data split by match, with a sealed test set |
| 27 explanations: 23 first time, 4 repaired, 0 templates | Verifier pass rate, 23 Nov (not accuracy) |
| 494 + 116 = 610 tests; 6 known limits | API + labeller tests, no GPU |

## Words to avoid

- "Accurate" or "verified correct". Say **"passes our verifier"**.
- "Fine-tuned", "hybrid retrieval", "Ancient fully supported".
- Any number you are not sure of. Say: **"We haven't measured that yet; every run is traced, so we can compute it."**
