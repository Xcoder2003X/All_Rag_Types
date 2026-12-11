"""
Step 3 (Category 1 - Naive RAG): Embed chunks, run cosine similarity search,
and inspect raw top-k retrieved chunks + scores.

No LLM generation yet. The goal is to SEE retrieval quality/failures.

Uses OpenRouter embeddings endpoint (OpenAI-compatible).
Set your key in the environment before running:
  PowerShell: $env:OPENROUTER_API_KEY="..."
  then:       python 01_naive_rag/embed_and_search.py
"""

from __future__ import annotations

import argparse
import json
import os
import textwrap
import urllib.request
from pathlib import Path
import ssl
import urllib.request

# À placer uniquement pour un test ponctuel en local
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

import numpy as np

from chunk_docs import load_and_chunk


OPENROUTER_EMBEDDINGS_URL = "https://openrouter.ai/api/v1/embeddings"


def get_embeddings(texts: list[str], model: str, api_key: str) -> list[list[float]]:
    """Call OpenRouter embeddings endpoint and return one vector per input text."""
    payload = {
        "model": model,
        "input": texts,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OPENROUTER_EMBEDDINGS_URL,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            # Optional but nice for OpenRouter analytics; safe defaults.
            "HTTP-Referer": "http://localhost",
            "X-Title": "RAG_SYST learning demo",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120 , context=ssl_context) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Embeddings API error {e.code}: {detail}") from e

    # OpenAI-compatible shape: {"data": [{"index": 0, "embedding": [...]}, ...]}
    rows = sorted(body["data"], key=lambda x: x["index"])
    return [row["embedding"] for row in rows]


def cosine_similarity_matrix(query_vecs: np.ndarray, doc_vecs: np.ndarray) -> np.ndarray:
    """Return matrix of shape (n_queries, n_docs) with cosine similarities."""
    # Normalize to unit vectors so dot product == cosine similarity.
    q = query_vecs / (np.linalg.norm(query_vecs, axis=1, keepdims=True) + 1e-12)
    d = doc_vecs / (np.linalg.norm(doc_vecs, axis=1, keepdims=True) + 1e-12)
    return q @ d.T


def load_questions(questions_path: Path) -> list[dict]:
    """
    Parse questions.md in a simple, explicit way.
    Expects blocks like:
      ## Q1 — ...
      - **Question:** "..."
      - **Trap label:** `[...]`
    """
    text = questions_path.read_text(encoding="utf-8")
    blocks = text.split("\n## ")[1:]  # skip header
    questions = []
    for block in blocks:
        lines = block.strip().splitlines()
        title = lines[0].strip()
        qid = title.split()[0].strip()  # Q1
        question = ""
        trap = ""
        for line in lines[1:]:
            if line.startswith("- **Question:**"):
                # extract text inside quotes
                start = line.find('"')
                end = line.rfind('"')
                if start != -1 and end > start:
                    question = line[start + 1:end]
                else:
                    question = line.split(":", 1)[1].strip()
            if line.startswith("- **Trap label:**"):
                trap = line.split(":", 1)[1].strip()
        if question:
            questions.append({"id": qid, "title": title, "question": question, "trap": trap})
    return questions


def main() -> None:
    parser = argparse.ArgumentParser(description="Embed chunks and inspect top-k retrieval.")
    parser.add_argument("--dataset", default="datasets/homewave_router")
    parser.add_argument("--questions", default="datasets/homewave_router/questions.md")
    parser.add_argument("--max-chars", type=int, default=350)
    parser.add_argument("--overlap", type=int, default=50)
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--model", default="nvidia/nemotron-3.5-embed-8b:free")
    args = parser.parse_args()

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise SystemExit(
            "Missing OPENROUTER_API_KEY environment variable.\n"
            "PowerShell: $env:OPENROUTER_API_KEY='your_key_here'\n"
            "Then run this script again."
        )

    dataset_dir = Path(args.dataset)
    chunks = load_and_chunk(dataset_dir, max_chars=args.max_chars, overlap=args.overlap)
    questions = load_questions(Path(args.questions))

    print("=" * 80)
    print("STEP 3: EMBED + VECTOR SEARCH (no generation)")
    print(f"model={args.model}")
    print(f"chunks={len(chunks)}  questions={len(questions)}  top_k={args.top_k}")
    print("=" * 80)
    print()

    # Embed chunks
    print("Embedding chunks...")
    chunk_texts = [c.text for c in chunks]
    chunk_vectors = get_embeddings(chunk_texts, model=args.model, api_key=api_key)
    doc_vecs = np.array(chunk_vectors, dtype=np.float32)
    print(f"Chunk embeddings shape: {doc_vecs.shape}  (n_chunks, embedding_dim)")

    # Embed questions
    print("Embedding questions...")
    q_texts = [q["question"] for q in questions]
    q_vectors = get_embeddings(q_texts, model=args.model, api_key=api_key)
    q_vecs = np.array(q_vectors, dtype=np.float32)
    print(f"Question embeddings shape: {q_vecs.shape}")
    print()

    scores = cosine_similarity_matrix(q_vecs, doc_vecs)

    # Show top-k for each question
    for qi, q in enumerate(questions):
        q_scores = scores[qi]
        top_idx = np.argsort(-q_scores)[: args.top_k]

        print("=" * 80)
        print(f"{q['id']} {q['trap']}")
        print(f"Q: {q['question']}")
        print("-" * 80)
        for rank, idx in enumerate(top_idx, start=1):
            c = chunks[idx]
            score = float(q_scores[idx])
            preview = c.text.replace("\n", " ").strip()
            preview = textwrap.shorten(preview, width=180, placeholder="...")
            print(f"  rank {rank} | score={score:.4f} | {c.doc_name} | chunk {c.chunk_index}")
            print(f"           {preview}")
        print()

    # Small extra: show where the "expected" evidence landed for quick inspection.
    print("=" * 80)
    print("NOTE: Inspect whether the top-k contains the evidence docs listed in questions.md.")
    print("If a needed doc is missing or outranked, that's a retrieval failure we can show on video.")
    print("=" * 80)


if __name__ == "__main__":
    main()
