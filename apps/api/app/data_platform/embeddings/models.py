"""
Canonical embedding models for WaterDIP.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


def utc_now() -> datetime:
    return datetime.now(
        timezone.utc
    )


class EmbeddingRecord(BaseModel):
    """
    Canonical vector representation of one WaterDIP chunk.
    """

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
    )

    id: str

    chunk_id: str
    document_id: str
    dataset_id: str | None = None

    provider: str
    model: str

    dimensions: int = Field(
        gt=0
    )

    vector: list[float]

    content_hash: str

    created_at: datetime = Field(
        default_factory=utc_now
    )

    metadata: dict[str, Any] = Field(
        default_factory=dict
    )

    @field_validator("vector")
    @classmethod
    def validate_vector(
        cls,
        value: list[float],
    ) -> list[float]:
        if not value:
            raise ValueError(
                "Embedding vector cannot be empty."
            )

        return value


class EmbeddingBatchMetrics(BaseModel):
    """Runtime metrics for one embedding batch."""

    model_config = ConfigDict(
        extra="forbid",
    )

    batch_index: int = Field(
        ge=0
    )

    item_count: int = Field(
        ge=0
    )

    duration_ms: float = Field(
        ge=0
    )

    items_per_second: float = Field(
        ge=0
    )

    device: str | None = None

    gpu_memory_allocated_mb: float | None = None
    gpu_memory_reserved_mb: float | None = None


class EmbeddingRunMetrics(BaseModel):
    """Aggregate metrics for one embedding pipeline execution."""

    model_config = ConfigDict(
        extra="forbid",
    )

    provider: str
    model: str
    device: str | None = None

    total_items: int = Field(
        ge=0
    )

    batch_count: int = Field(
        ge=0
    )

    duration_ms: float = Field(
        ge=0
    )

    items_per_second: float = Field(
        ge=0
    )

    cache_hits: int = Field(
        default=0,
        ge=0,
    )

    cache_misses: int = Field(
        default=0,
        ge=0,
    )

    batches: list[
        EmbeddingBatchMetrics
    ] = Field(
        default_factory=list
    )


class EmbeddingPipelineResult(BaseModel):
    """Embedding records plus execution telemetry."""

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
    )

    records: list[
        EmbeddingRecord
    ]

    metrics: EmbeddingRunMetrics