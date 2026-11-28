"""
Deterministic embedding batching.
"""

from __future__ import annotations

from collections.abc import (
    Iterator,
    Sequence,
)
from typing import TypeVar


T = TypeVar("T")


def batches(
    items: Sequence[T],
    batch_size: int,
) -> Iterator[
    tuple[int, Sequence[T]]
]:
    if batch_size <= 0:
        raise ValueError(
            "batch_size must be greater than zero."
        )

    batch_index = 0

    for start in range(
        0,
        len(items),
        batch_size,
    ):
        yield (
            batch_index,
            items[
                start:start + batch_size
            ],
        )

        batch_index += 1