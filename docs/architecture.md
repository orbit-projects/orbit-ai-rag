# Architecture

## Purpose and ownership

Provide document, chunking, embedding, retrieval, reranking, and provenance contracts. Reuse
`orbit-vector` and `orbit-search` instead of implementing storage backends. Generation composition
is not part of the current API.

The current package does not import or depend on `orbit-ai`; it owns the provider-neutral document,
embedding, and retrieval models and protocols listed above. Provider-specific behavior, credentials,
transport details, and vendor error translation belong in provider adapters.

The current implementation defines bounded `SourceDocument`, `DocumentChunk`, `TextEmbedding`,
`RetrievalQuery`, `RetrievalHit`, and `RetrievalResult` models. `CharacterChunker` uses half-open
Python character offsets and explicit overlap, and rejects output exceeding 10,000 chunks per
document before allocating chunk models. `TextEmbedder`, `Retriever`, and `Reranker` are
structural integration points; no generation pipeline, storage or vendor implementation is bundled.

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
