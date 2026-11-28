"""
Provider abstraction for WaterDIP embeddings.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(
    frozen=True,
    slots=True,
)
class EmbeddingProviderInfo:
    """Static provider/model information."""

    provider_name: str
    model_name: str
    dimensions: int
    device: str | None = None


class EmbeddingProvider(ABC):
    """
    Provider-independent embedding interface.

    Implementations may execute:
    - locally on CPU,
    - locally on CUDA,
    - through a model server,
    - or through a hosted API.
    """

    @property
    @abstractmethod
    def info(
        self,
    ) -> EmbeddingProviderInfo:
        """Describe the active provider/model."""

    @abstractmethod
    def embed(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """
        Embed a batch of texts.

        Output ordering must exactly match input ordering.
        """

    def warmup(
        self,
    ) -> None:
        """
        Optional model warm-up hook.

        Providers may override this when useful.
        """

        return None

    def close(
        self,
    ) -> None:
        """Optional provider cleanup hook."""

        return None