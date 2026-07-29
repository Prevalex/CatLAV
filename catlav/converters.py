"""Small tolerant value converters for application-owned field descriptors."""

from __future__ import annotations

from typing import Any


FALSE_STRINGS = frozenset({"", "NONE", "FALSE", "NUL", "NULL", "-", "_", "N", "NO", "0", "0.0", "EMPTY"})


def _is_blank_value(value: Any) -> bool:
    return value is None or str(value).strip() == ""


def to_any(value: Any = None) -> Any:
    """Return ``value`` unchanged, including ``None``."""
    return value


def to_bool(value: Any = False, none: bool | None = False) -> bool | None:
    """Convert a supplier value to boolean using CatLAV's tolerant convention.

    ``None`` returns the caller-selected ``none`` value. Strings are stripped
    and compared case-insensitively with :data:`FALSE_STRINGS`; every other
    non-empty string is true. Non-strings use Python's ``bool`` conversion.
    """
    if value is None:
        return none
    if isinstance(value, str):
        stripped = value.strip().upper()
        return bool(stripped) and stripped not in FALSE_STRINGS
    return bool(value)


def to_str(value: Any = "", none: str | None = "") -> str | None:
    """Convert and strip a value, returning ``none`` when input is ``None``."""
    if value is None:
        return none
    return value.strip() if isinstance(value, str) else str(value).strip()


def to_int(value: Any = 0, none: int | None = 0) -> int | None:
    """Convert a supplier value to ``int`` with zero as the invalid fallback.

    ``None`` returns the caller-selected ``none`` value. Blank or
    non-convertible values return ``0``; a non-boolean integer is returned
    unchanged.
    """
    if value is None:
        return none
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if _is_blank_value(value):
        return 0
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def to_float(value: Any = 0.0, none: float | None = 0.0) -> float | None:
    """Convert a supplier value to ``float`` with zero as invalid fallback.

    ``None`` returns the caller-selected ``none`` value. Blank or
    non-convertible values return ``0.0``; an existing float is returned
    unchanged.
    """
    if value is None:
        return none
    if isinstance(value, float):
        return value
    if _is_blank_value(value):
        return 0.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def to_bool_none(value: Any = False) -> bool | None:
    """Apply :func:`to_bool` while preserving an input ``None``."""
    if value is None:
        return None
    return to_bool(value)


def to_int_none(value: Any = 0) -> int | None:
    """Apply :func:`to_int` while preserving an input ``None``."""
    if value is None:
        return None
    return to_int(value)


def to_float_none(value: Any = 0.0) -> float | None:
    """Apply :func:`to_float` while preserving an input ``None``."""
    if value is None:
        return None
    return to_float(value)


def to_str_none(value: Any = "") -> str | None:
    """Apply :func:`to_str` while preserving an input ``None``."""
    if value is None:
        return None
    return to_str(value)
