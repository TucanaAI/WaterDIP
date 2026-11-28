"""
Embedding provider registry.
"""

from __future__ import annotations

from .base import EmbeddingProvider
from .exceptions import (
    DuplicateEmbeddingProviderError,
    EmbeddingProviderNotFoundError,
)


class EmbeddingProviderRegistry:

    def __init__(self) -> None:
        self._providers: dict[
            str,
            EmbeddingProvider,
        ] = {}

    def register(
        self,
        provider: EmbeddingProvider,
        *,
        replace: bool = False,
    ) -> None:
        name = (
            provider.info.provider_name
            .strip()
            .lower()
        )

        if (
            name in self._providers
            and not replace
        ):
            raise DuplicateEmbeddingProviderError(
                (
                    f"Embedding provider "
                    f"'{name}' is already registered."
                )
            )

        self._providers[name] = provider

    def get(
        self,
        name: str,
    ) -> EmbeddingProvider:
        key = name.strip().lower()

        try:
            return self._providers[key]
        except KeyError as exc:
            raise EmbeddingProviderNotFoundError(
                (
                    f"Embedding provider "
                    f"'{name}' is not registered."
                )
            ) from exc

    def names(
        self,
    ) -> list[str]:
        return sorted(
            self._providers
        )