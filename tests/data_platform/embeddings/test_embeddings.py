from __future__ import annotations

import hashlib

import pytest

from app.data_platform.embeddings import (
    DeterministicEmbeddingProvider,
    EmbeddingPipeline,
    EmbeddingProviderRegistry,
    InMemoryEmbeddingCache,
)
from app.data_platform.parsing import (
    ChunkPosition,
    ChunkType,
    DocumentChunk,
)


def make_chunk(
    index: int,
    text: str,
) -> DocumentChunk:
    return DocumentChunk.create(
        document_id="wd-doc-test",
        dataset_id="test-dataset",
        index=index,
        text=text,
        chunk_type=ChunkType.TEXT,
        position=ChunkPosition(
            index=index,
        ),
    )


def test_deterministic_provider() -> None:
    provider = (
        DeterministicEmbeddingProvider(
            dimensions=16
        )
    )

    first = provider.embed(
        ["reservoir pressure"]
    )[0]

    second = provider.embed(
        ["reservoir pressure"]
    )[0]

    assert first == second
    assert len(first) == 16


def test_different_texts_differ() -> None:
    provider = (
        DeterministicEmbeddingProvider()
    )

    vectors = provider.embed(
        [
            "oil production",
            "water injection",
        ]
    )

    assert vectors[0] != vectors[1]


def test_embedding_pipeline() -> None:
    provider = (
        DeterministicEmbeddingProvider(
            dimensions=32
        )
    )

    pipeline = EmbeddingPipeline(
        provider,
        batch_size=2,
    )

    chunks = [
        make_chunk(
            0,
            "Reservoir pressure is stable.",
        ),
        make_chunk(
            1,
            "Water injection increased.",
        ),
        make_chunk(
            2,
            "Oil production declined.",
        ),
    ]

    result = pipeline.run(
        chunks
    )

    assert len(
        result.records
    ) == 3

    assert (
        result.metrics.total_items
        == 3
    )

    assert (
        result.metrics.batch_count
        == 2
    )

    assert (
        result.metrics.cache_misses
        == 3
    )

    assert all(
        len(record.vector) == 32
        for record in result.records
    )


def test_cache() -> None:
    provider = (
        DeterministicEmbeddingProvider()
    )

    cache = (
        InMemoryEmbeddingCache()
    )

    pipeline = EmbeddingPipeline(
        provider,
        cache=cache,
    )

    chunks = [
        make_chunk(
            0,
            "Gamma ray log.",
        )
    ]

    first = pipeline.run(
        chunks
    )

    second = pipeline.run(
        chunks
    )

    assert (
        first.metrics.cache_misses
        == 1
    )

    assert (
        second.metrics.cache_hits
        == 1
    )

    assert (
        first.records[0].vector
        == second.records[0].vector
    )


def test_embedding_ids_are_deterministic() -> None:
    provider = (
        DeterministicEmbeddingProvider()
    )

    chunk = make_chunk(
        0,
        "Volve reservoir.",
    )

    first = EmbeddingPipeline(
        provider
    ).run(
        [chunk]
    )

    second = EmbeddingPipeline(
        provider
    ).run(
        [chunk]
    )

    assert (
        first.records[0].id
        == second.records[0].id
    )


def test_registry() -> None:
    registry = (
        EmbeddingProviderRegistry()
    )

    provider = (
        DeterministicEmbeddingProvider()
    )

    registry.register(
        provider
    )

    assert (
        registry.get(
            "deterministic"
        )
        is provider
    )


def test_embedding_content_hash() -> None:
    provider = (
        DeterministicEmbeddingProvider()
    )

    chunk = make_chunk(
        0,
        "Reservoir engineering.",
    )

    result = EmbeddingPipeline(
        provider
    ).run(
        [chunk]
    )

    expected = hashlib.sha256(
        chunk.text.encode("utf-8")
    ).hexdigest()

    assert (
        result.records[0]
        .content_hash
        == expected
    )