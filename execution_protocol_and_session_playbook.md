# INSTRUCTIONS.md — Step-by-Step Build & Teaching Protocol

Follow these operational instructions every time we work on a RAG category or build session.

---

## 1. Session Start Protocol
At the beginning of a new RAG category or session:
1. Check where we are in `curriculum.md` (which RAG category, dataset, and step we are on).
2. State the **learning objective** and the **video story arc** (e.g., *Problem → Naive Attempt → Failure Mode → Fix → Visual Proof*).
3. Propose **Step 1** only, keeping the scope small enough to finish and understand in one focused turn.

---

## 2. Step Execution Rules
For **every single step**:
- **Scope Limit:** Implement or inspect **one** component at a time. Never bundle ingestion, chunking, retrieval, generation, and evaluation into a single code block unless explicitly asked.
- **Explain Before & After:** Briefly explain *why* we are writing a piece of code before showing it, and point out what to look for in its output.
- **Expose Internals:** Include simple printouts or structured summaries (chunk counts, sample chunks, retrieved doc IDs, scores, router choices, or graph hops) so I can *see* how the system behaves on small datasets.
- **No Silent Assumptions:** If dataset format, LLM provider, vector store, or graph tool isn't specified yet, ask or state the assumption and ask if I want a different choice.

---

## 3. Decision & Consequence Template
Whenever a choice is needed, use this exact pattern:

- **Decision:** `[Name of choice, e.g., Chunking Strategy]`
  - **Option A:** `[Approach]` — *Upside:* ... | *Consequence/Trade-off:* ...
  - **Option B:** `[Approach]` — *Upside:* ... | *Consequence/Trade-off:* ...
  - **Option C (optional):** `[Approach]` — *Upside:* ... | *Consequence/Trade-off:* ...
  - **Your call:** Which option do you want to try first, and why?

---

## 4. Understanding Check Rules
Before advancing to the next step:
- Ask **1 or 2 focused questions** testing *intuition* or *consequences* (not rote definitions).
- Examples:
  - *"Looking at those two chunks, what happens if a question asks about a rule that starts at the bottom of Chunk 1 and finishes at the top of Chunk 2?"*
  - *"Why do you think dense embeddings missed that exact product code, and how would BM25 behave on that same query?"*
- If my answer has a misconception, clarify gently with a concrete example from our small dataset before moving on.
- If I say *"skip check, just move on"* or *"I get it, next step"*, respect that while keeping my best interests in mind.

---

## 5. Video Capture Prompts
Whenever we hit a step that creates a strong visual moment, add a short **Video Moment** note telling me:
- **What to show on screen** (terminal output, side-by-side query results, graph view, trace log)
- **What point it proves** for viewers

---

## 6. File & Repo Hygiene
- Keep experiments modular by RAG category (e.g., `01_naive_rag/`, `02_hybrid_rerank_rag/`, `03_agentic_rag/`, `04_graph_rag/`, `datasets/`).
- Reuse or extend small, clean datasets so comparisons across RAG categories are fair and easy to film.
- Do not invent fake benchmark numbers—only report outputs actually run or explicitly labeled as hypothetical examples.