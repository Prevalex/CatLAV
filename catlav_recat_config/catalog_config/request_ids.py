"""Application-owned vocabulary for supplier transport request identifiers."""

from enum import StrEnum


class RequestId(StrEnum):
    """Transport request identifiers supported by this application."""

    catalog = "catalog"
    currency = "currency"
    groups = "groups"
    open_connection = "open_connection"
    close_connection = "close_connection"
    vendors = "vendors"


REQUEST_IDS: tuple[RequestId, ...] = tuple(RequestId)


__all__ = ["REQUEST_IDS", "RequestId"]
