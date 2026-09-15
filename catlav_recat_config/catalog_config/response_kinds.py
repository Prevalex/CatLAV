"""Application-owned vocabulary for supplier response semantics."""

from enum import StrEnum


class ResponseKind(StrEnum):
    """Semantic response kinds supported by this application."""

    catalog = "catalog"
    groups = "groups"
    extended = "extended"
    rate = "rate"


RESPONSE_KINDS: tuple[ResponseKind, ...] = tuple(ResponseKind)


__all__ = ["RESPONSE_KINDS", "ResponseKind"]


