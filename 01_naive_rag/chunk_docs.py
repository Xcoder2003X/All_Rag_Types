"""
Step 2 (Category 1 - Naive RAG): Structure-aware chunking with overlap.

What this does:
- Reads all .md docs from a dataset folder.
- Splits each doc into blocks (paragraphs/headings) using blank lines.
- Packs blocks into chunks up to max_chars.
- Adds character overlap between consecutive chunks from the same doc.
- Prints a summary (doc -> #chunks) and sample chunks for inspection.

No embeddings, no retrieval, no LLM - just chunking so we can SEE the pieces.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Chunk:
    doc_name: str
    chunk_index: int  # 1-based within the doc
    text: str


def split_into_blocks(text: str) -> list[str]:
    """Split on blank lines. Keeps headings/paragraphs as blocks."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    return blocks


def chunk_text(text: str, max_chars: int = 350, overlap: int = 50) -> list[str]:
    """
    Structure-aware packer:
    - pack paragraph blocks up to max_chars
    - when a chunk is full, start next chunk with a tail overlap
    - if a single block is too large, hard-split it (with overlap)
    """
    if overlap >= max_chars:
        raise ValueError("overlap must be smaller than max_chars")

    blocks = split_into_blocks(text)
    chunks: list[str] = []
    current = ""

    def flush_current() -> None:
        nonlocal current
        if current.strip():
            chunks.append(current.strip())
        current = ""

    for block in blocks:
        candidate = f"{current}\n\n{block}".strip() if current else block

        if len(candidate) <= max_chars:
            current = candidate
            continue

        # Current chunk is full; flush it.
        if current:
            flush_current()
            # Start next chunk with overlap tail from previous chunk.
            tail = chunks[-1][-overlap:].strip() if overlap > 0 else ""
            current = f"{tail}\n\n{block}".strip() if tail else block
        else:
            # The block itself is the current content (too big to fit as candidate with nothing).
            current = block

        # Hard-split if a single block (or block+tail) is still too large.
        while len(current) > max_chars:
            chunks.append(current[:max_chars].strip())
            tail = current[max_chars - overlap:max_chars].strip() if overlap > 0 else ""
            current = f"{tail}\n{current[max_chars:]}".strip() if tail else current[max_chars:].strip()

    flush_current()
    return chunks


def load_and_chunk(dataset_dir: Path, max_chars: int, overlap: int) -> list[Chunk]:
    all_chunks: list[Chunk] = []
    md_files = sorted(dataset_dir.glob("*.md"))
    # Exclude question files from retrieval corpus; we want only "knowledge" docs.
    md_files = [p for p in md_files if p.name.lower() != "questions.md"]

    for path in md_files:
        text = path.read_text(encoding="utf-8")
        pieces = chunk_text(text, max_chars=max_chars, overlap=overlap)
        for i, piece in enumerate(pieces, start=1):
            all_chunks.append(Chunk(doc_name=path.name, chunk_index=i, text=piece))
    return all_chunks


def print_summary(chunks: list[Chunk], max_chars: int, overlap: int) -> None:
    print("=" * 72)
    print("CHUNKING SUMMARY (Step 2)")
    print(f"max_chars={max_chars}  overlap={overlap}")
    print("=" * 72)

    # Per-doc counts
    doc_names = []
    seen = set()
    for c in chunks:
        if c.doc_name not in seen:
            doc_names.append(c.doc_name)
            seen.add(c.doc_name)

    print(f"{'DOC':40} {'CHUNKS':>6} {'CHARS':>8}")
    print("-" * 72)
    for name in doc_names:
        doc_chunks = [c for c in chunks if c.doc_name == name]
        total_chars = sum(len(c.text) for c in doc_chunks)
        print(f"{name:40} {len(doc_chunks):>6} {total_chars:>8}")
    print("-" * 72)
    print(f"{'TOTAL':40} {len(chunks):>6} {sum(len(c.text) for c in chunks):>8}")
    print()


def print_samples(chunks: list[Chunk], doc_names: list[str]) -> None:
    for name in doc_names:
        doc_chunks = [c for c in chunks if c.doc_name == name]
        if not doc_chunks:
            continue
        print("=" * 72)
        print(f"SAMPLES FROM: {name}  ({len(doc_chunks)} chunk(s))")
        print("=" * 72)
        for c in doc_chunks:
            print(f"[{c.doc_name} | chunk {c.chunk_index}/{len(doc_chunks)} | {len(c.text)} chars]")
            print(c.text)
            print("-" * 72)
        print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Chunk dataset docs (structure-aware).")
    parser.add_argument("--dataset", default="datasets/homewave_router", help="Path to dataset folder")
    parser.add_argument("--max-chars", type=int, default=350)
    parser.add_argument("--overlap", type=int, default=50)
    args = parser.parse_args()

    dataset_dir = Path(args.dataset)
    chunks = load_and_chunk(dataset_dir, max_chars=args.max_chars, overlap=args.overlap)
    print_summary(chunks, max_chars=args.max_chars, overlap=args.overlap)

    # Show a few docs that are likely to split (good for video/inspection).
    interesting = ["07_factory_reset.md", "10_error_hw_err_05.md", "12_firmware_release_notes.md"]
    print_samples(chunks, interesting)


if __name__ == "__main__":
    main()
