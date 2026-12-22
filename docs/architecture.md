# Architecture

## Purpose and ownership

Provide document, chunking, embedding, retrieval, reranking, provenance, and generation composition contracts. Reuse orbit-vector and orbit-search instead of implementing storage backends.

This repository owns the named boundary above. It depends on `orbit-ai` for shared AI contracts when needed and must not copy those contracts into a private parallel namespace. Provider-specific behavior, credentials, transport details, and vendor error translation belong in provider adapters.

The current implementation defines bounded `SourceDocument`, `DocumentChunk`, `TextEmbedding`,
`RetrievalQuery`, `RetrievalHit`, and `RetrievalResult` models. `CharacterChunker` uses half-open
Python character offsets and explicit overlap. `TextEmbedder`, `Retriever`, and `Reranker` are
structural integration points; no storage or vendor implementation is bundled.

## Contract principles

- Use typed, validated Pydantic v2 models at public data boundaries where validation is required.
- Make ownership, cancellation, retries, timeouts, resource cleanup, and error redaction explicit.
- Keep network services and provider SDKs out of deterministic unit tests.
- Use capability interfaces and small adapters so applications can replace providers.
- Version public contracts deliberately and document compatibility changes.

## Security boundary

Treat prompts, documents, model output, tool results, and provider errors as untrusted input. Do not log secrets, raw credentials, or sensitive prompt and response content by default. Any operation that can invoke tools, spend provider credits, or transmit user data must be explicit and bounded.

## Integration

Applications compose this package with Orbit's existing vector, search, secret, tracing, metrics, and runtime packages where relevant. Dependencies remain optional unless this package cannot fulfill its documented contract without them. Cross-repository integration tests must use local fakes by default; live tests require an explicit marker and documented credentials.
