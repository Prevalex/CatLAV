from __future__ import annotations

from .mapping import supplier_to_own
from .schema import SUPPLIER_FIELDS, SUPPLIER_NAME, SupplierKey, supplier_descriptor


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {},
    "parsers": {
        "catalog": {
            "kind": "items",
            "path": "",
        },
        "groups": {
            "kind": "groups",
            "path": "",
            "transform": {},
        },
    },
    "source_descriptor": supplier_descriptor,
    "to_own": supplier_to_own,
}


__all__ = [
    "SUPPLIER_FIELDS",
    "SupplierKey",
    "SUPPLIER_NAME",
    "supplier_config",
    "supplier_descriptor",
    "supplier_to_own",
]
