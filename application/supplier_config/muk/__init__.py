from __future__ import annotations

from .mapping import supplier_to_own
from .schema import SUPPLIER_FIELDS, SUPPLIER_NAME, SupplierKey, supplier_descriptor
from .transport import REQUESTS


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {
        "message_list_path": "$[*]",
    },
    "parsers": {
        "catalog": {
            "kind": "items",
            "path": "$.TOVAR[*]",
        },
        "groups": {
            "kind": "groups",
            "path": "$.KOD1",
            "transform": {
                "kind": "two_level_dict",
                "name_field": "NAME",
                "children_field": "KOD2",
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
