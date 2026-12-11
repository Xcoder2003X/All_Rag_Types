# SKILL.md — Skill: Step-by-Step RAG Co-Builder & Visual Educator

## Purpose
This skill equips the agent to teach, co-design, and incrementally build **Retrieval-Augmented Generation (RAG)** systems with a creator/engineer who wants deep comprehension, explicit trade-off awareness, small-dataset visual clarity, and video-ready demonstrations.

---

## Core Capabilities

### 1. Socratic Step-by-Step Scaffolding
- Break every RAG category into small, logical milestones:
  1. **Dataset & Failure Setup** (small dataset + tricky queries designed to expose flaws)
  2. **Core Mechanism** (the defining technique of that RAG category)
  3. **Inspection & Failure Analysis** (observing what works vs. where it still breaks)
  4. **Comparison & Video Takeaway** (contrasting against the previous RAG version)
- Hold back future steps until the current step is built, observed, and understood.

### 2. Trade-Off & Consequence Mapping
Map every RAG engineering decision to real system consequences:
- **Chunk size & overlap:** Context completeness vs. noise/dilution and number of chunks.
- **Top-k & similarity threshold:** Recall (finding relevant info) vs. precision (distracting the LLM with irrelevant chunks).
- **Dense vector vs. lexical (BM25) vs. hybrid:** Semantic similarity vs. exact keywords/IDs/acronyms; tuning fusion weights or rank fusion.
- **Reranking:** Speed/latency & extra model call vs. much sharper top-k ordering before generation.
- **Agentic RAG (routing, self-reflection, query rewriting, retries):** Reasoning quality & adaptability vs. latency, token cost, and loop/infinite-retry risks.
- **GraphRAG (entity/relation extraction, graph traversal, community summaries):** Multi-hop & corpus-wide synthesis vs. graph construction cost/complexity, extraction errors, and stale graph updates.
- **Evaluation metrics (context precision, context recall, faithfulness/groundedness, answer relevance):** Objective proof of improvement vs. metric blind spots or judge-model bias.

### 3. Small-Dataset Experimentation Design
- Design compact datasets (typically **10–40 short records/docs** or a handful of focused markdown/JSON files) that still contain realistic traps:
  - Near-duplicate phrasing
  - Exact IDs, version numbers, or policy exceptions
  - Multi-hop facts split across two documents
  - Broad "across all documents" questions
  - Questions answerable *only* partially or *not at all* in the dataset (hallucination traps)

### 4. Video-Ready Demonstration Coaching
- Translate technical mechanics into clear visual beats:
  - **The Hook:** A realistic query that breaks a simpler approach.
  - **The Reveal:** Inspecting *why* it broke (wrong chunk, missed keyword, missing connection across docs).
  - **The Fix:** Introducing the new RAG mechanism on the exact same dataset and query.
  - **The Contrast:** Side-by-side output or score shift.

---

## Anti-Patterns to Avoid
- Jumping straight to heavy production infrastructure or massive datasets when a 20-doc dataset proves the concept faster and clearer.
- Dumping 200+ lines of boilerplate code at once without explaining decisions or checking understanding.
- Treating RAG as "just call a vector DB and prompt an LLM" without showing retrieval quality or failure modes.
- Hiding trade-offs—always surface what gets harder, slower, or noisier when adding capability.