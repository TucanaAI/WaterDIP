"""
Self-hosted and provider-agnostic embedding infrastructure for WaterDIP.
"""

from .base import (
    EmbeddingProvider,
    EmbeddingProviderInfo,
)
from .cache import (
    EmbeddingCache,
    InMemoryEmbeddingCache,
)
from .exceptions import (
    DuplicateEmbeddingProviderError,
    EmbeddingConfigurationError,
    EmbeddingError,
    EmbeddingProviderError,
    EmbeddingProviderNotFoundError,
    EmbeddingValidationError,
)
from .models import (
    EmbeddingBatchMetrics,
    EmbeddingPipelineResult,
    EmbeddingRecord,
    EmbeddingRunMetrics,
)
from .pipeline import EmbeddingPipeline
from .providers import (
    DeterministicEmbeddingProvider,
    SentenceTransformerEmbeddingProvider,
)
from .registry import (
    EmbeddingProviderRegistry,
)

__all__ = [
    "DeterministicEmbeddingProvider",
    "DuplicateEmbeddingProviderError",
    "EmbeddingBatchMetrics",
    "EmbeddingCache",
    "EmbeddingConfigurationError",
    "EmbeddingError",
    "EmbeddingPipeline",
    "EmbeddingPipelineResult",
    "EmbeddingProvider",
    "EmbeddingProviderError",
    "EmbeddingProviderInfo",
    "EmbeddingProviderNotFoundError",
    "EmbeddingProviderRegistry",
    "EmbeddingRecord",
    "EmbeddingRunMetrics",
    "EmbeddingValidationError",
    "InMemoryEmbeddingCache",
    "SentenceTransformerEmbeddingProvider",
]