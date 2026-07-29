from __future__ import annotations

from typing import TYPE_CHECKING

from application.response_kinds import ResponseKind

from .mapping import supplier_to_own
from .schema import SUPPLIER_FIELDS, SUPPLIER_NAME, SupplierKey, supplier_descriptor
from .transport import REQUESTS

if TYPE_CHECKING:
    from catlav import MappingRule


MAPPINGS: dict[ResponseKind, MappingRule] = {
    ResponseKind.catalog: {
        "source_descriptor": supplier_descriptor,
        "mapping": supplier_to_own,
    },
}


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {
        "status_path": "$.response.status",
        "ok_value": "1",
        "message_path": "$.response.error",
    },
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$.response.result.productgroup[*].products.product",
        },
        ResponseKind.groups: {
            "kind": "groups",
            "path": "$.root.categorieslist.category[*]",
            "transform": {
                "kind": "fields",
                "fields": ["@parentID", "@id", "#text"],
            },
        },
    },
    "mappings": MAPPINGS,
    "requests": REQUESTS,
}


__all__ = [
    "SUPPLIER_FIELDS",
    "SupplierKey",
    "SUPPLIER_NAME",
    "supplier_descriptor",
    "supplier_to_own",
    "supplier_config",
]
