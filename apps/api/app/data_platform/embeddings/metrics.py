"""
Runtime metrics helpers for WaterDIP model inference.
"""

from __future__ import annotations


def cuda_memory_metrics(
    device: str | None,
) -> tuple[
    float | None,
    float | None,
]:
    """
    Return allocated/reserved CUDA memory in MiB.

    Returns (None, None) for CPU or unavailable CUDA.
    """

    if (
        device is None
        or not device.startswith("cuda")
    ):
        return None, None

    try:
        import torch

        if not torch.cuda.is_available():
            return None, None

        if ":" in device:
            device_index = int(
                device.split(
                    ":",
                    maxsplit=1,
                )[1]
            )
        else:
            device_index = (
                torch.cuda.current_device()
            )

        allocated = (
            torch.cuda.memory_allocated(
                device_index
            )
            / 1024**2
        )

        reserved = (
            torch.cuda.memory_reserved(
                device_index
            )
            / 1024**2
        )

        return (
            float(allocated),
            float(reserved),
        )
    except (
        ImportError,
        RuntimeError,
        ValueError,
    ):
        return None, None