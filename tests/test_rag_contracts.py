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
"""Tests for bounded source chunking and retrieval models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from orbit_ai_rag import (
    CharacterChunker,
    ChunkingOptions,
    DocumentChunk,
    RetrievalHit,
    RetrievalQuery,
    RetrievalResult,
    SourceDocument,
    TextEmbedding,
)


def test_character_chunker_preserves_source_offsets_and_overlap() -> None:
    document = SourceDocument(document_id="doc-1", content="abcdefghij", metadata={"lang": "en"})
    chunks = CharacterChunker(ChunkingOptions(chunk_size=4, overlap=1)).split(document)

    assert [chunk.text for chunk in chunks] == ["abcd", "defg", "ghij"]
    assert [(chunk.start_offset, chunk.end_offset) for chunk in chunks] == [
        (0, 4),
        (3, 7),
        (6, 10),
    ]
    assert all(chunk.document_id == "doc-1" for chunk in chunks)
    assert all(chunk.metadata == {"lang": "en"} for chunk in chunks)


def test_character_chunker_handles_unicode_character_offsets() -> None:
    document = SourceDocument(document_id="unicode", content="A🛰️BC")
    chunks = CharacterChunker(ChunkingOptions(chunk_size=2, overlap=0)).split(document)

    assert "".join(chunk.text for chunk in chunks) == document.content
    assert chunks[0].end_offset == 2


def test_chunk_options_reject_overlap_that_prevents_progress() -> None:
    with pytest.raises(ValidationError, match="smaller than chunk_size"):
        ChunkingOptions(chunk_size=4, overlap=4)


def test_character_chunker_rejects_more_than_its_bounded_chunk_count() -> None:
    document = SourceDocument(document_id="large", content="x" * 10_001)
    chunker = CharacterChunker(ChunkingOptions(chunk_size=1, overlap=0))

    with pytest.raises(ValueError, match="more than 10,000 chunks"):
        chunker.split(document)


def test_document_chunk_validates_half_open_offsets() -> None:
    with pytest.raises(ValidationError, match="offset span"):
        DocumentChunk(
            chunk_id="doc-1:0",
            document_id="doc-1",
            index=0,
            text="wrong size",
            start_offset=0,
            end_offset=3,
        )


def test_retrieval_result_cannot_exceed_requested_top_k() -> None:
    query = RetrievalQuery(text="question", top_k=1)
    chunk = DocumentChunk(
        chunk_id="doc-1:0",
        document_id="doc-1",
        index=0,
        text="source text",
        start_offset=0,
        end_offset=11,
    )
    hit = RetrievalHit(chunk=chunk, score=0.8)

    with pytest.raises(ValidationError, match="more hits than query.top_k"):
        RetrievalResult(query=query, hits=(hit, hit), duration_ms=5)


def test_embeddings_reject_non_finite_values() -> None:
    with pytest.raises(ValidationError, match="finite"):
        TextEmbedding(model_id="embedding-model", values=(0.1, float("nan")))
