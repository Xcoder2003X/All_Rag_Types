# CURRICULUM.md — RAG Categories & Step-by-Step Build Roadmap

This roadmap covers core and high-impact RAG categories using **small, inspectable datasets** so we can build incrementally, understand every piece, and create clear video demos.

---

## Shared Foundation: Small "Tricky" Datasets (`datasets/`)
Before or alongside Category 1, we will create 1–2 compact datasets (e.g., a **Mini Product & Support Docs** dataset and/or a **Mini Incident & Policy Notes** dataset of ~15–30 short items) containing intentional test cases:
- Exact codes/terms (good for testing lexical/hybrid search)
- Split facts across two notes (good for testing multi-hop / agentic / graph retrieval)
- Corpus-wide themes/risks (good for testing GraphRAG vs. vector RAG)
- Unanswerable / out-of-scope questions (good for testing grounding & corrective checks)

---

## Category 1: Naive / Baseline RAG (`01_naive_rag`)
**Goal:** Understand the minimal end-to-end RAG loop and see where basic chunking + vector similarity fails.
- **Step 1:** Inspect or create a small starter dataset and write 5–6 test questions (including trap questions).
- **Step 2:** Decide on chunking method & size/overlap; split documents and inspect sample chunks.
- **Step 3:** Generate embeddings and store/query them; inspect raw top-k retrieved chunks and similarity scores.
- **Step 4:** Pass retrieved context to the LLM with a grounded prompt; inspect answers and log failure cases.
- **Step 5 (Video Prep):** Run a "before" demo showing exact retrieval/answer failures and why they happened.

---

## Category 2: Hybrid Search + Reranking RAG (`02_hybrid_rerank_rag`)
**Goal:** Fix keyword misses and noisy top-k ordering without overcomplicating the architecture.
- **Step 1:** Reuse the same dataset & tricky queries from Category 1 so comparisons are apples-to-apples.
- **Step 2:** Add keyword/lexical search (e.g., BM25) alongside dense vector search; decide how to combine/fuse results.
- **Step 3:** Compare Vector-only vs. BM25 vs. Hybrid rankings on exact terms and semantic queries.
- **Step 4:** Add a reranking stage on candidate chunks; inspect how chunk order changes before generation.
- **Step 5 (Video Prep):** Side-by-side comparison showing exact-match + semantic wins and cleaner context.

---

## Category 3: Agentic RAG (`03_agentic_rag`)
**Goal:** Let an LLM agent make decisions—routing queries, checking retrieval quality, rewriting queries, or retrying—instead of running a blind single pass.
- **Step 1:** Identify queries where a single fixed retrieval pass fails (e.g., ambiguous query, multi-part question, poor initial chunks, or need for a structured filter/tool).
- **Step 2:** Design the agent's decision loop (e.g., Route → Retrieve → Grade Context → Rewrite/Retry or Answer) and discuss cost/loop risks.
- **Step 3:** Build retrieval/search tools and a context-grading step; inspect what the agent grades and why.
- **Step 4:** Wire up query rewriting / fallback / loop guardrails (max retries) and trace full execution steps.
- **Step 5 (Video Prep):** Record a step-by-step agent trace showing bad retrieval caught and corrected before answering.

---

## Category 4: GraphRAG (`04_graph_rag`)
**Goal:** Capture relationships across entities and answer broad or multi-hop questions across documents that isolated vector chunks miss.
- **Step 1:** Pick multi-document / multi-entity questions (e.g., *"How do X, Y, and Z connect across these notes?"* or *"What recurring risks appear across these records?"*).
- **Step 2:** Decide how entities and relationships are extracted and represented (lightweight graph schema/JSON/NetworkX or graph store) and inspect extraction errors.
- **Step 3:** Implement graph traversal / entity-neighbor lookup (and optionally combine with vector search).
- **Step 4:** Compare standard RAG vs. GraphRAG on relational and corpus-wide questions; inspect which extra context GraphRAG surfaces.
- **Step 5 (Video Prep):** Visual comparison showing graph connections vs. disconnected vector chunks on the same prompt.

---

## Category 5: Evaluation & Grounding Loop (`05_eval_and_grounding`)
**Goal:** Move from "looks good to me" to measurable checks and hallucination reduction.
- **Step 1:** Define practical checks on our small test set (context relevance/recall, groundedness/faithfulness, and answer correctness).
- **Step 2:** Run a lightweight evaluation script across two RAG versions we already built.
- **Step 3:** Inspect a failing test case using the metrics to pinpoint whether retrieval or generation caused the failure.
- **Step 4 (Video Prep):** Show real evaluation results and a concrete fix driven by a metric rather than guesswork.