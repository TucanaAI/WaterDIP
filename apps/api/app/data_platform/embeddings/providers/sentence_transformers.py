"""
Self-hosted SentenceTransformers embedding provider.
"""

from __future__ import annotations

from typing import Any

from ..base import (
    EmbeddingProvider,
    EmbeddingProviderInfo,
)
from ..exceptions import (
    EmbeddingConfigurationError,
    EmbeddingProviderError,
)


class SentenceTransformerEmbeddingProvider(
    EmbeddingProvider
):
    """
    Local embedding inference using SentenceTransformers.

    Supports CPU and CUDA execution.
    """

    def __init__(
        self,
        model_name: str,
        *,
        device: str | None = None,
        normalize_embeddings: bool = True,
        trust_remote_code: bool = False,
    ) -> None:
        try:
            import torch
            from sentence_transformers import (
                SentenceTransformer,
            )
        except ImportError as exc:
            raise EmbeddingConfigurationError(
                (
                    "SentenceTransformers provider requires "
                    "'sentence-transformers' and PyTorch."
                )
            ) from exc

        if device is None:
            device = (
                "cuda"
                if torch.cuda.is_available()
                else "cpu"
            )

        if (
            device.startswith("cuda")
            and not torch.cuda.is_available()
        ):
            raise EmbeddingConfigurationError(
                (
                    f"CUDA device '{device}' was requested "
                    "but PyTorch reports CUDA is unavailable."
                )
            )

        self._device = device
        self._model_name = model_name
        self._normalize_embeddings = (
            normalize_embeddings
        )

        try:
            self._model = SentenceTransformer(
                model_name,
                device=device,
                trust_remote_code=(
                    trust_remote_code
                ),
            )
        except Exception as exc:
            raise EmbeddingProviderError(
                (
                    "Failed to load SentenceTransformers "
                    f"model '{model_name}'."
                )
            ) from exc

        dimension = (
            self._model
            .get_embedding_dimension() #renamed: old name is get_sentence_embedding_dimension()
        )

        if dimension is None:
            raise EmbeddingProviderError(
                (
                    "Embedding model did not report "
                    "its output dimension."
                )
            )

        self._dimensions = int(
            dimension
        )

    @property
    def info(
        self,
    ) -> EmbeddingProviderInfo:
        return EmbeddingProviderInfo(
            provider_name=(
                "sentence_transformers"
            ),
            model_name=self._model_name,
            dimensions=self._dimensions,
            device=self._device,
        )

    def embed(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        if not texts:
            return []

        try:
            embeddings = self._model.encode(
                texts,
                batch_size=len(texts),
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=(
                    self._normalize_embeddings
                ),
            )

        except Exception as exc:
            raise EmbeddingProviderError(
                (
                    "SentenceTransformers "
                    "embedding inference failed."
                )
            ) from exc

        return embeddings.astype(
            "float32",
            copy=False,
        ).tolist()

    def warmup(
        self,
    ) -> None:
        """
        Run a small inference to initialize model/CUDA execution paths.
        """

        self.embed(
            [
                (
                    "WaterDIP reservoir engineering "
                    "embedding warmup."
                )
            ]
        )

    @property
    def model(
        self,
    ) -> Any:
        """
        Expose the underlying model for advanced experimentation.

        Production pipeline code should not depend on this property.
        """

        return self._model