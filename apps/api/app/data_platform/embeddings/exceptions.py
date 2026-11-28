"""
Embedding-specific exceptions for WaterDIP.
"""


class EmbeddingError(Exception):
    """Base exception for WaterDIP embedding failures."""


class EmbeddingConfigurationError(EmbeddingError):
    """Invalid embedding configuration."""


class EmbeddingProviderError(EmbeddingError):
    """Embedding provider execution failed."""


class EmbeddingValidationError(EmbeddingError):
    """Embedding output failed validation."""


class EmbeddingProviderNotFoundError(
    EmbeddingError
):
    """Requested embedding provider was not registered."""


class DuplicateEmbeddingProviderError(
    EmbeddingError
):
    """Embedding provider name already exists."""