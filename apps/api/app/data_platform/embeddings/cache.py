"""
Embedding cache abstractions.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from threading import RLock


class EmbeddingCache(ABC):

    @abstractmethod
    def get(
        self,
        key: str,
    ) -> list[float] | None:
        ...

    @abstractmethod
    def set(
        self,
        key: str,
        vector: list[float],
    ) -> None:
        ...


class InMemoryEmbeddingCache(
    EmbeddingCache
):
    """Thread-safe process-local embedding cache."""

    def __init__(self) -> None:
        self._values: dict[
            str,
            list[float],
        ] = {}

        self._lock = RLock()

    def get(
        self,
        key: str,
    ) -> list[float] | None:
        with self._lock:
            value = self._values.get(
                key
            )

            if value is None:
                return None

            return list(value)

    def set(
        self,
        key: str,
        vector: list[float],
    ) -> None:
        with self._lock:
            self._values[key] = list(
                vector
            )

    def clear(
        self,
    ) -> None:
        with self._lock:
            self._values.clear()