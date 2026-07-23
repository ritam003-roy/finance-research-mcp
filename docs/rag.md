# RAG preparation

The `rag/interfaces.py` contracts prepare the project for filing retrieval
without committing to an embedding provider or vector database. They cover:

- SEC filing retrieval (`FilingSource`)
- filing chunking with provenance (`DocumentChunker`)
- embedding generation (`EmbeddingProvider`)
- vector indexing and retrieval (`VectorStore`)

The planned pipeline is:

```text
10-K / 10-Q -> section extraction (MD&A, risk factors) -> chunking
-> embeddings -> vector store -> attributable retrieval for MCP tools
```

No filings are downloaded or embedded by the current server. This keeps the
default service lightweight and prevents unbounded storage or data-retention
costs.
