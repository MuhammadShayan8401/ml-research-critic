"""
Lightweight local document retrieval.

No vector database, no paid embedding API. Documents in `knowledge/`
are loaded, split into overlapping chunks, and scored against the
user's research idea using simple token overlap (a bag-of-words
Jaccard-style score with light TF weighting). The top-K chunks are
returned to the agent as grounding context.

This is intentionally simple per the project's MVP scope. See
docs/ARCHITECTURE.md for notes on how this could be swapped for a
local embedding model later without changing the public interface
(`retrieve`).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from app.config import get_settings

_WORD_RE = re.compile(r"[a-zA-Z0-9']+")

# Common English stopwords are excluded from scoring so retrieval keys
# off meaningful terms instead of "the", "and", "with", etc.
_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "else", "for",
    "to", "of", "in", "on", "at", "by", "with", "is", "are", "was",
    "were", "be", "been", "being", "this", "that", "these", "those",
    "it", "its", "as", "from", "into", "than", "so", "such", "not",
    "no", "do", "does", "did", "will", "would", "should", "could",
    "can", "may", "might", "i", "we", "you", "they", "he", "she",
    "my", "our", "your", "their", "about", "using", "use", "want",
    "would", "improve", "model",
}


@dataclass
class Chunk:
    filename: str
    text: str
    index: int


@dataclass
class ScoredChunk:
    chunk: Chunk
    score: float


def _tokenize(text: str) -> list[str]:
    return [
        w.lower()
        for w in _WORD_RE.findall(text)
        if w.lower() not in _STOPWORDS and len(w) > 1
    ]


def _load_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _load_pdf_file(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        return ""
    try:
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        # A corrupt or unreadable PDF should not crash retrieval for
        # the rest of the knowledge base.
        return ""


def _split_into_chunks(filename: str, text: str, chunk_size: int, overlap: int) -> list[Chunk]:
    """Split text into overlapping character-window chunks, breaking on
    paragraph boundaries where possible so chunks stay readable."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return []

    chunks: list[Chunk] = []
    buffer = ""
    for para in paragraphs:
        candidate = f"{buffer}\n\n{para}".strip() if buffer else para
        if len(candidate) <= chunk_size:
            buffer = candidate
            continue

        if buffer:
            chunks.append(Chunk(filename=filename, text=buffer, index=len(chunks)))
            # keep a small overlap tail from the end of the previous chunk
            tail = buffer[-overlap:] if overlap > 0 else ""
            buffer = f"{tail}\n\n{para}".strip() if tail else para
        else:
            # A single paragraph longer than chunk_size: hard-split it.
            for start in range(0, len(para), chunk_size - overlap):
                piece = para[start:start + chunk_size]
                chunks.append(Chunk(filename=filename, text=piece, index=len(chunks)))
            buffer = ""

    if buffer:
        chunks.append(Chunk(filename=filename, text=buffer, index=len(chunks)))

    return chunks


def load_knowledge_chunks(knowledge_dir: str | None = None) -> list[Chunk]:
    """Load and chunk every supported file under the knowledge directory."""
    settings = get_settings()
    directory = Path(knowledge_dir or settings.knowledge_dir)
    if not directory.is_absolute():
        # Resolve relative to this file so it works no matter the CWD
        # the server was launched from.
        directory = (Path(__file__).resolve().parents[3] / "knowledge").resolve()

    if not directory.exists():
        return []

    all_chunks: list[Chunk] = []
    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue
        if path.name.lower() == "readme.md":
            # The folder's own instructions, not research content -- skip it
            # so it never pollutes retrieval results.
            continue
        suffix = path.suffix.lower()
        if suffix in (".txt", ".md"):
            text = _load_text_file(path)
        elif suffix == ".pdf":
            text = _load_pdf_file(path)
        else:
            continue

        if not text.strip():
            continue

        all_chunks.extend(
            _split_into_chunks(path.name, text, settings.chunk_size, settings.chunk_overlap)
        )

    return all_chunks


def _score_chunk(query_tokens: Counter, chunk_tokens: list[str]) -> float:
    if not chunk_tokens:
        return 0.0
    chunk_counts = Counter(chunk_tokens)
    overlap = sum(min(query_tokens[t], chunk_counts[t]) for t in query_tokens if t in chunk_counts)
    if overlap == 0:
        return 0.0
    # Normalize a little by chunk length so short, dense chunks aren't
    # buried under long ones that happen to contain a few shared words.
    return overlap / (len(chunk_tokens) ** 0.5)


def retrieve(query: str, knowledge_dir: str | None = None, top_k: int | None = None) -> list[ScoredChunk]:
    """Return the top-K most relevant knowledge chunks for a query.

    Chunks with a zero score are never returned -- if nothing in the
    knowledge base overlaps with the query, the caller gets an empty
    list rather than arbitrary "closest" text.
    """
    settings = get_settings()
    k = top_k or settings.retrieval_top_k

    chunks = load_knowledge_chunks(knowledge_dir)
    if not chunks:
        return []

    query_tokens = Counter(_tokenize(query))
    if not query_tokens:
        return []

    scored = [
        ScoredChunk(chunk=c, score=_score_chunk(query_tokens, _tokenize(c.text)))
        for c in chunks
    ]
    scored = [s for s in scored if s.score > 0]
    scored.sort(key=lambda s: s.score, reverse=True)
    return scored[:k]
