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
"""Validated document, embedding, and retrieval contracts."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, JsonValue, model_validator

DocumentId = Annotated[str, Field(min_length=1, max_length=256)]
TextContent = Annotated[str, Field(min_length=1, max_length=4_194_304)]


class SourceDocument(BaseModel):
    """A bounded source text document with provider-neutral provenance."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    document_id: DocumentId
    content: TextContent
    source_uri: Annotated[str, Field(min_length=1, max_length=2048)] | None = None
    metadata: dict[str, JsonValue] = Field(default_factory=dict)


class ChunkingOptions(BaseModel):
    """Character window and overlap bounds for deterministic chunking."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    chunk_size: Annotated[int, Field(ge=1, le=100_000)] = 1000
    overlap: Annotated[int, Field(ge=0, le=99_999)] = 100

    @model_validator(mode="after")
    def _overlap_is_smaller_than_chunk(self) -> ChunkingOptions:
        if self.overlap >= self.chunk_size:
            raise ValueError("overlap must be smaller than chunk_size")
        return self


class DocumentChunk(BaseModel):
    """One text window tied to its source and half-open character offsets."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    chunk_id: Annotated[str, Field(min_length=1, max_length=300)]
    document_id: DocumentId
    index: Annotated[int, Field(ge=0, le=1_000_000)]
    text: TextContent
    start_offset: Annotated[int, Field(ge=0, le=4_194_304)]
    end_offset: Annotated[int, Field(gt=0, le=4_194_304)]
    metadata: dict[str, JsonValue] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _offsets_match_text(self) -> DocumentChunk:
        if self.end_offset <= self.start_offset:
            raise ValueError("end_offset must be greater than start_offset")
        if self.end_offset - self.start_offset != len(self.text):
            raise ValueError("offset span must match the chunk text length")
        return self


class TextEmbedding(BaseModel):
    """A finite, non-empty vector associated with its model identifier."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    model_id: Annotated[str, Field(min_length=1, max_length=256)]
    values: Annotated[tuple[float, ...], Field(min_length=1, max_length=65_536)]

    @model_validator(mode="after")
    def _all_values_are_finite(self) -> TextEmbedding:
        if any(value != value or value in (float("inf"), float("-inf")) for value in self.values):
            raise ValueError("embedding values must be finite")
        return self


class RetrievalQuery(BaseModel):
    """A bounded natural-language retrieval request."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    text: Annotated[str, Field(min_length=1, max_length=16_384)]
    top_k: Annotated[int, Field(ge=1, le=100)] = 5
    filters: dict[str, JsonValue] = Field(default_factory=dict)


class RetrievalHit(BaseModel):
    """One candidate chunk with a normalized relevance score from zero to one."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    chunk: DocumentChunk
    score: Annotated[float, Field(ge=0.0, le=1.0)]


class RetrievalResult(BaseModel):
    """Ordered retrieval output bounded by the query's requested result count."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    query: RetrievalQuery
    hits: Annotated[tuple[RetrievalHit, ...], Field(max_length=100)]
    duration_ms: Annotated[int, Field(ge=0, le=3_600_000)]

    @model_validator(mode="after")
    def _hits_respect_query_limit(self) -> RetrievalResult:
        if len(self.hits) > self.query.top_k:
            raise ValueError("retrieval returned more hits than query.top_k")
        return self
