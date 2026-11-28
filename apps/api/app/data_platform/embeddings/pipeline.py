"""
Provider-independent embedding pipeline for WaterDIP.

Handles batching, cache lookups, hashing, timing, dimensions and GPU memory telemetry.
"""

from __future__ import annotations

import hashlib
import math
import time
import uuid

from app.data_platform.parsing import (
    DocumentChunk,
)

from .base import EmbeddingProvider
from .batching import batches
from .cache import (
    EmbeddingCache,
    InMemoryEmbeddingCache,
)
from .exceptions import (
    EmbeddingValidationError,
)
from .metrics import (
    cuda_memory_metrics,
)
from .models import (
    EmbeddingBatchMetrics,
    EmbeddingPipelineResult,
    EmbeddingRecord,
    EmbeddingRunMetrics,
)


def content_hash(
    text: str,
) -> str:
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def cache_key(
    *,
    provider: str,
    model: str,
    text_hash: str,
) -> str:
    raw = (
        f"{provider}:"
        f"{model}:"
        f"{text_hash}"
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()


def embedding_id(
    *,
    chunk_id: str,
    provider: str,
    model: str,
    text_hash: str,
) -> str:
    value = ":".join(
        [
            chunk_id,
            provider,
            model,
            text_hash,
        ]
    )

    return (
        "wd-emb-"
        + str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                value,
            )
        )
    )


class EmbeddingPipeline:

    def __init__(
        self,
        provider: EmbeddingProvider,
        *,
        batch_size: int = 32,
        cache: EmbeddingCache | None = None,
    ) -> None:
        if batch_size <= 0:
            raise ValueError(
                "batch_size must be greater than zero."
            )

        self.provider = provider
        self.batch_size = batch_size

        self.cache = (
            cache
            if cache is not None
            else InMemoryEmbeddingCache()
        )

    def run(
        self,
        chunks: list[DocumentChunk],
    ) -> EmbeddingPipelineResult:
        info = self.provider.info

        run_start = time.perf_counter()

        records_by_index: dict[
            int,
            EmbeddingRecord,
        ] = {}

        misses: list[
            tuple[
                int,
                DocumentChunk,
                str,
                str,
            ]
        ] = []

        cache_hits = 0

        for index, chunk in enumerate(
            chunks
        ):
            text_hash = content_hash(
                chunk.text
            )

            key = cache_key(
                provider=info.provider_name,
                model=info.model_name,
                text_hash=text_hash,
            )

            cached = self.cache.get(
                key
            )

            if cached is not None:
                self._validate_vector(
                    cached,
                    info.dimensions,
                )

                records_by_index[index] = (
                    self._record(
                        chunk=chunk,
                        vector=cached,
                        text_hash=text_hash,
                        cache_hit=True,
                    )
                )

                cache_hits += 1

            else:
                misses.append(
                    (
                        index,
                        chunk,
                        text_hash,
                        key,
                    )
                )

        batch_metrics: list[
            EmbeddingBatchMetrics
        ] = []

        for (
            batch_index,
            batch_items,
        ) in batches(
            misses,
            self.batch_size,
        ):
            texts = [
                item[1].text
                for item in batch_items
            ]

            start = time.perf_counter()

            vectors = self.provider.embed(
                texts
            )

            duration_seconds = (
                time.perf_counter()
                - start
            )

            if len(vectors) != len(
                batch_items
            ):
                raise EmbeddingValidationError(
                    (
                        "Embedding provider returned "
                        f"{len(vectors)} vectors for "
                        f"{len(batch_items)} inputs."
                    )
                )

            for (
                item,
                vector,
            ) in zip(
                batch_items,
                vectors,
                strict=True,
            ):
                (
                    original_index,
                    chunk,
                    text_hash,
                    key,
                ) = item

                self._validate_vector(
                    vector,
                    info.dimensions,
                )

                self.cache.set(
                    key,
                    vector,
                )

                records_by_index[
                    original_index
                ] = self._record(
                    chunk=chunk,
                    vector=vector,
                    text_hash=text_hash,
                    cache_hit=False,
                )

            allocated, reserved = (
                cuda_memory_metrics(
                    info.device
                )
            )

            item_count = len(
                batch_items
            )

            batch_metrics.append(
                EmbeddingBatchMetrics(
                    batch_index=batch_index,
                    item_count=item_count,
                    duration_ms=(
                        duration_seconds
                        * 1000
                    ),
                    items_per_second=(
                        item_count
                        / duration_seconds
                        if duration_seconds > 0
                        else 0.0
                    ),
                    device=info.device,
                    gpu_memory_allocated_mb=(
                        allocated
                    ),
                    gpu_memory_reserved_mb=(
                        reserved
                    ),
                )
            )

        records = [
            records_by_index[index]
            for index in range(
                len(chunks)
            )
        ]

        duration_seconds = (
            time.perf_counter()
            - run_start
        )

        metrics = EmbeddingRunMetrics(
            provider=info.provider_name,
            model=info.model_name,
            device=info.device,
            total_items=len(chunks),
            batch_count=len(
                batch_metrics
            ),
            duration_ms=(
                duration_seconds * 1000
            ),
            items_per_second=(
                len(chunks)
                / duration_seconds
                if duration_seconds > 0
                else 0.0
            ),
            cache_hits=cache_hits,
            cache_misses=len(
                misses
            ),
            batches=batch_metrics,
        )

        return EmbeddingPipelineResult(
            records=records,
            metrics=metrics,
        )

    def _record(
        self,
        *,
        chunk: DocumentChunk,
        vector: list[float],
        text_hash: str,
        cache_hit: bool,
    ) -> EmbeddingRecord:
        info = self.provider.info

        return EmbeddingRecord(
            id=embedding_id(
                chunk_id=chunk.id,
                provider=info.provider_name,
                model=info.model_name,
                text_hash=text_hash,
            ),
            chunk_id=chunk.id,
            document_id=chunk.document_id,
            dataset_id=chunk.dataset_id,
            provider=info.provider_name,
            model=info.model_name,
            dimensions=info.dimensions,
            vector=vector,
            content_hash=text_hash,
            metadata={
                "device": info.device,
                "cache_hit": cache_hit,
                "chunk_type": (
                    chunk.chunk_type.value
                    if hasattr(
                        chunk.chunk_type,
                        "value",
                    )
                    else str(
                        chunk.chunk_type
                    )
                ),
            },
        )

    @staticmethod
    def _validate_vector(
        vector: list[float],
        expected_dimensions: int,
    ) -> None:
        if len(vector) != (
            expected_dimensions
        ):
            raise EmbeddingValidationError(
                (
                    "Embedding dimension mismatch: "
                    f"expected "
                    f"{expected_dimensions}, "
                    f"received {len(vector)}."
                )
            )

        if not all(
            math.isfinite(value)
            for value in vector
        ):
            raise EmbeddingValidationError(
                (
                    "Embedding vector contains "
                    "NaN or infinite values."
                )
            )