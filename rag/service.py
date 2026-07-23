"""In-memory, attributable SEC filing retrieval for Version 2."""

from __future__ import annotations

import logging
import re
from collections import Counter
from dataclasses import dataclass

from rag.interfaces import DocumentChunk, FilingDocument

logger = logging.getLogger(__name__)
_TOKEN_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9-]{1,}")


@dataclass(frozen=True, slots=True)
class RetrievedChunk:
    """A filing chunk with a transparent lexical relevance score."""

    chunk: DocumentChunk
    score: int

    def as_dict(self) -> dict[str, object]:
        return {"text": self.chunk.text, "metadata": dict(self.chunk.metadata), "score": self.score}


class InMemoryFilingRAG:
    """Chunk and search SEC filing text without external vector infrastructure."""

    def __init__(self, chunk_size: int = 1_200, overlap: int = 150) -> None:
        if chunk_size <= overlap or overlap < 0:
            raise ValueError("chunk_size must be greater than overlap, and overlap cannot be negative.")
        self._chunk_size = chunk_size
        self._overlap = overlap
        self._chunks: dict[str, list[DocumentChunk]] = {}

    def index(self, document: FilingDocument) -> int:
        """Chunk a filing and return the number of chunks indexed for its CIK."""
        text = _strip_html(document.text)
        if not text:
            raise ValueError("Filing text contains no indexable content.")
        chunks = []
        step = self._chunk_size - self._overlap
        for index, start in enumerate(range(0, len(text), step)):
            segment = text[start : start + self._chunk_size]
            if len(segment.strip()) < 40:
                continue
            chunks.append(DocumentChunk(f"{document.accession_number}:{index}", segment, {"cik": document.cik, "accession_number": document.accession_number, "form_type": document.form_type, "filing_date": document.filing_date, "section": document.section}))
        self._chunks.setdefault(document.cik, []).extend(chunks)
        logger.info("Indexed %s chunks for CIK %s.", len(chunks), document.cik)
        return len(chunks)

    def search(self, cik: str, query: str, limit: int = 5) -> list[RetrievedChunk]:
        """Return ranked chunks using deterministic token-overlap retrieval."""
        if not query.strip() or limit <= 0:
            raise ValueError("query must be non-empty and limit must be greater than zero.")
        query_tokens = Counter(_tokens(query))
        results = []
        for chunk in self._chunks.get(cik, []):
            score = sum((Counter(_tokens(chunk.text)) & query_tokens).values())
            if score:
                results.append(RetrievedChunk(chunk, score))
        return sorted(results, key=lambda item: item.score, reverse=True)[:limit]


def _strip_html(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


def _tokens(text: str) -> list[str]:
    return [token.lower() for token in _TOKEN_PATTERN.findall(text)]
