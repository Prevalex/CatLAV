from __future__ import annotations

from catlav_recat_config.catalog_config.response_kinds import ResponseKind

from .mapping import supplier_to_own
from .schema import (
    SUPPLIER_FIELDS,
    SUPPLIER_NAME,
    SupplierKey,
    supplier_descriptor,
)
from .transport import REQUESTS


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {
        "status_path": "$.status",
        "ok_value": "ok",
        "message_path": "$.report",
    },
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$.result.products[*]",
        },
        ResponseKind.groups: {
            "kind": "groups",
            # Descend through every level; existence includes roots with parent_id=0.
            "path": "$.result..[?(@.parent_id)]",
            "transform": {
                "kind": "fields",
                "fields": ["parent_id", "id", "name"],
            },
        },
        ResponseKind.vendors: {
            "kind": "items",
            "path": "$.result[*]",
        },
    },
    "mappings": {
        ResponseKind.catalog: {
            "source_descriptor": supplier_descriptor,
            "mapping": supplier_to_own,
        },
    },
    "requests": REQUESTS,
}

__all__ = [
    "SUPPLIER_FIELDS",
    "SUPPLIER_NAME",
    "SupplierKey",
    "supplier_config",
    "supplier_descriptor",
    "supplier_to_own",
]
