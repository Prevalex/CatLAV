from __future__ import annotations

from .mapping import supplier_to_own
from .schema import SUPPLIER_FIELDS, TAG, SupplierKey, supplier_descriptor


supplier_config = {
    "name": TAG,
    "error": {
        "status_path": "$.response.status",
        "ok_value": "1",
        "message_path": "$.response.error",
    },
    "cat": {
        "kind": "items",
        "path": "$.response.result.productgroup[*].products.product",
    },
    "grp": {
        "kind": "groups",
        "path": "$.root.categorieslist.category[*]",
        "transform": {
            "kind": "fields",
            "fields": ["@parentID", "@id", "#text"],
        },
    },
    "source_descriptor": supplier_descriptor,
    "to_own": supplier_to_own,
}


__all__ = [
    "SUPPLIER_FIELDS",
    "SupplierKey",
    "TAG",
    "supplier_descriptor",
    "supplier_to_own",
    "supplier_config",
]
