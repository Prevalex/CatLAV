from __future__ import annotations

from .mapping import supplier_to_own
from .schema import SUPPLIER_FIELDS, SUPPLIER_NAME, SupplierKey, supplier_descriptor
from .transport import REQUESTS


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {
        "status_path": "$.response.status",
        "ok_value": "1",
        "message_path": "$.response.error",
    },
    "parsers": {
        "catalog": {
            "kind": "items",
            "path": "$.response.result.productgroup[*].products.product",
        },
        "groups": {
            "kind": "groups",
            "path": "$.root.categorieslist.category[*]",
            "transform": {
                "kind": "fields",
                "fields": ["@parentID", "@id", "#text"],
            },
        },
    },
    "source_descriptor": supplier_descriptor,
    "to_own": supplier_to_own,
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
