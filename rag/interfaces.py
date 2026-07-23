"""Provider-neutral contracts for SEC filing retrieval-augmented generation."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class FilingDocument:
    """A source filing before chunking and embedding."""

    cik: str
    accession_number: str
    form_type: str
    filing_date: str
    section: str
    text: str


@dataclass(frozen=True, slots=True)
class DocumentChunk:
    """An attributable text segment suitable for vector indexing."""

    chunk_id: str
    text: str
    metadata: Mapping[str, str]


class FilingSource(Protocol):
    """Fetch raw 10-K, 10-Q, MD&A, and risk-factor source material."""

    def fetch(self, cik: str, form_type: str, accession_number: str) -> FilingDocument: ...


class DocumentChunker(Protocol):
    """Split a filing while retaining SEC provenance metadata."""

    def chunk(self, document: FilingDocument) -> Sequence[DocumentChunk]: ...


class EmbeddingProvider(Protocol):
    """Generate embeddings for normalized filing chunks."""

    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]: ...


class VectorStore(Protocol):
    """Store and retrieve embedded filing chunks without vendor coupling."""

    def upsert(self, chunks: Sequence[DocumentChunk], vectors: Sequence[Sequence[float]]) -> None: ...

    def query(self, vector: Sequence[float], limit: int = 5) -> Sequence[DocumentChunk]: ...
