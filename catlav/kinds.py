"""Internal normalization shared by response-kind consumers."""

from __future__ import annotations

from typing import Any


def normalize_response_kind(value: Any) -> str:
    """Return a canonical non-empty response-kind name.

    The library deliberately validates only the shape of the name. The
    application-owned registry decides which canonical names are allowed.
    """
    if not isinstance(value, str):
        raise ValueError("response_kind должен быть строкой.")
    normalized = value.strip().lower()
    if not normalized:
        raise ValueError("response_kind не должен быть пустым.")
    return normalized

