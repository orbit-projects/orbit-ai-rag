# Changelog

All notable changes to `orbit-ai-rag` are documented here.

## [0.1.0a1] - Unreleased

### Changed

- Remove workspace-specific install instructions and state that generation composition is not part
  of the current public API.
- Reject chunking requests that would produce more than 10,000 chunks for one document.
- Clarified that generation and provider/storage integrations are deferred and removed the unused
  `orbit-ai` runtime dependency and CI checkout.
- Point package metadata source, issue, and documentation links to the Orbit Projects repository.

### Added

- Added a deterministic character-chunking example and clarified its offset and provider limits.
- Added a development guide covering CI checks, contract compatibility, security, and releases.
- Documented workspace installation and clarified that the package is not currently on PyPI.
- Established the initial repository boundary and development policy.
- Added bounded Pydantic document, chunk, embedding, query, retrieval, and ranking contracts.
- Added deterministic overlapping character chunking and embedding, retriever, and reranker protocols.
