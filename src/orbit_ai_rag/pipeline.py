# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Deterministic text preparation and small RAG pipeline protocols."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

from orbit_ai_rag.models import (
    ChunkingOptions,
    DocumentChunk,
    RetrievalHit,
    RetrievalQuery,
    RetrievalResult,
    SourceDocument,
    TextEmbedding,
)

_MAX_CHUNKS_PER_DOCUMENT = 10_000


class CharacterChunker:
    """Split source text into bounded, overlapping character windows.

    One document may produce at most 10,000 chunks. The limit is checked before creating chunk
    models so small window settings cannot allocate an unbounded result tuple.
    """

    def __init__(self, options: ChunkingOptions | None = None) -> None:
        """Use validated options or the conservative default window."""
        self.options = options or ChunkingOptions()

    def split(self, document: SourceDocument) -> tuple[DocumentChunk, ...]:
        """Return source-preserving chunks with half-open Unicode character offsets."""
        content = document.content
        step = self.options.chunk_size - self.options.overlap
        chunk_count = (
            1
            if len(content) <= self.options.chunk_size
            else 1
            + (len(content) - self.options.chunk_size + step - 1) // step
        )
        if chunk_count > _MAX_CHUNKS_PER_DOCUMENT:
            raise ValueError(
                f"Chunking would create more than {_MAX_CHUNKS_PER_DOCUMENT:,} chunks."
            )

        chunks: list[DocumentChunk] = []
        start = 0
        index = 0
        while start < len(content):
            end = min(start + self.options.chunk_size, len(content))
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{document.document_id}:{index}",
                    document_id=document.document_id,
                    index=index,
                    text=content[start:end],
                    start_offset=start,
                    end_offset=end,
                    metadata=document.metadata,
                )
            )
            if end == len(content):
                break
            start = end - self.options.overlap
            index += 1
        return tuple(chunks)


@runtime_checkable
class DocumentChunker(Protocol):
    """Split one source document while retaining document identity and offsets."""

    def split(self, document: SourceDocument) -> Sequence[DocumentChunk]:
        """Return bounded chunks in source order."""


@runtime_checkable
class TextEmbedder(Protocol):
    """Encode a bounded batch of texts using one configured embedding model."""

    async def embed(self, texts: Sequence[str]) -> Sequence[TextEmbedding]:
        """Return one finite vector per input text in the same order."""


@runtime_checkable
class Retriever(Protocol):
    """Retrieve ranked source chunks from an application-owned index."""

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Return no more than the requested top_k results."""


@runtime_checkable
class Reranker(Protocol):
    """Reorder existing candidates without inventing source text or provenance."""

    async def rerank(
        self, query: RetrievalQuery, candidates: Sequence[RetrievalHit]
    ) -> Sequence[RetrievalHit]:
        """Return a permutation or subset of the supplied candidates."""
