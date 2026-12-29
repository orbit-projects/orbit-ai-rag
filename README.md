# Orbit AI Rag

Composable retrieval-augmented generation building blocks for Orbit AI.

## Scope

Provide bounded document, chunk, embedding, and retrieval models; deterministic character-window
chunking; and structural embedding, retrieval, and reranking protocols. Generation composition,
provider adapters, and storage integrations are deferred. Use `orbit-vector` and `orbit-search`
when an application needs storage backends.

## Architecture

See [the architecture guide](docs/architecture.md) for ownership, contracts, security boundaries, and planned integration points. This package follows Orbit's plugin-first design: contracts stay provider-neutral, optional implementations remain replaceable, and provider credentials are never embedded in source or examples.

## Status

This repository is in pre-alpha development. The initial version provides bounded Pydantic document, chunk, embedding, and retrieval types; deterministic character-window chunking; and structural embedding, retriever, and reranker protocols. It does not include a vector database, provider SDK, or live model pipeline.

## Installation

The package supports Python 3.11 through 3.14 and depends on Pydantic. Resolve it through the
package source selected for your application.

Use `orbit-vector` or `orbit-search` through an adapter when you need storage or retrieval
backends; Orbit AI RAG does not duplicate those packages.

## Deterministic chunking example

The implemented chunker splits text by Python character offsets. It does not tokenize text or call
an embedding model:

```python
from orbit_ai_rag import CharacterChunker, ChunkingOptions, SourceDocument

document = SourceDocument(
    document_id="guide",
    source_uri="file:///docs/guide.txt",
    content="Orbit keeps retrieval contracts separate from provider implementations.",
    metadata={"format": "text"},
)
chunker = CharacterChunker(ChunkingOptions(chunk_size=32, overlap=4))

for chunk in chunker.split(document):
    print(chunk.index, chunk.start_offset, chunk.end_offset, chunk.text)
```

Offsets are half-open (`start_offset` is included and `end_offset` is excluded), and metadata and
document identity are preserved on each chunk. A split is rejected before allocation when it would
produce more than 10,000 chunks. Use an adapter for embeddings and storage.

## Development

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [development guide](docs/development.md) before
making changes. Use deterministic local tests by default. Provider calls, model downloads, paid
APIs, and external services must remain opt-in.

## Security and license

Report vulnerabilities using [SECURITY.md](SECURITY.md). This project is licensed under Apache-2.0; see [LICENSE](LICENSE).
