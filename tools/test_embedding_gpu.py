from __future__ import annotations

import json

from app.data_platform.embeddings import (
    EmbeddingPipeline,
    SentenceTransformerEmbeddingProvider,
)
from app.data_platform.parsing import (
    ChunkPosition,
    ChunkType,
    DocumentChunk,
)


MODEL_NAME = (
    "sentence-transformers/"
    "all-MiniLM-L6-v2"
)


def make_chunk(
    index: int,
    text: str,
) -> DocumentChunk:
    return DocumentChunk.create(
        document_id="wd-doc-gpu-test",
        dataset_id="gpu-test",
        index=index,
        text=text,
        chunk_type=ChunkType.TEXT,
        position=ChunkPosition(
            index=index,
        ),
    )


def main() -> None:
    provider = (
        SentenceTransformerEmbeddingProvider(
            model_name=MODEL_NAME,
            device=None,
        )
    )

    print(
        "Provider:",
        provider.info,
    )

    print(
        "Warming model..."
    )

    provider.warmup()

    chunks = [
        make_chunk(
            0,
            (
                "Reservoir pressure declined "
                "during production."
            ),
        ),
        make_chunk(
            1,
            (
                "Water injection was increased "
                "to maintain reservoir pressure."
            ),
        ),
        make_chunk(
            2,
            (
                "Gamma ray response indicates "
                "changes in lithology."
            ),
        ),
        make_chunk(
            3,
            (
                "Water cut increased following "
                "water breakthrough."
            ),
        ),
    ]

    pipeline = EmbeddingPipeline(
        provider,
        batch_size=4,
    )

    result = pipeline.run(
        chunks
    )

    print(
        json.dumps(
            result.metrics.model_dump(
                mode="json"
            ),
            indent=2,
        )
    )

    print(
        "Embedding dimensions:",
        result.records[0].dimensions,
    )


if __name__ == "__main__":
    main()