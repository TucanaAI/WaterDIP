"""
Deterministic embedding provider for tests and CI.

This provider is not intended for semantic retrieval.
"""

from __future__ import annotations

import hashlib
import math

from ..base import (
    EmbeddingProvider,
    EmbeddingProviderInfo,
)


class DeterministicEmbeddingProvider(
    EmbeddingProvider
):
    """
    Generate repeatable pseudo-embeddings from text.

    Useful for testing pipeline behaviour without loading ML models.
    """

    def __init__(
        self,
        dimensions: int = 16,
    ) -> None:
        if dimensions <= 0:
            raise ValueError(
                "dimensions must be greater than zero."
            )

        self._dimensions = dimensions

    @property
    def info(
        self,
    ) -> EmbeddingProviderInfo:
        return EmbeddingProviderInfo(
            provider_name="deterministic",
            model_name="sha256-test",
            dimensions=self._dimensions,
            device="cpu",
        )

    def embed(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        return [
            self._embed_one(text)
            for text in texts
        ]

    def _embed_one(
        self,
        text: str,
    ) -> list[float]:
        values: list[float] = []

        counter = 0

        while (
            len(values)
            < self._dimensions
        ):
            digest = hashlib.sha256(
                (
                    f"{counter}:{text}"
                ).encode("utf-8")
            ).digest()

            for byte in digest:
                value = (
                    float(byte) / 127.5
                ) - 1.0

                values.append(value)

                if (
                    len(values)
                    >= self._dimensions
                ):
                    break

            counter += 1

        magnitude = math.sqrt(
            sum(
                value * value
                for value in values
            )
        )

        if magnitude > 0:
            values = [
                value / magnitude
                for value in values
            ]

        return values