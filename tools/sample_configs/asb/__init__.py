from __future__ import annotations

from .mapping import supplier_to_own
from .schema import SUPPLIER_FIELDS, TAG, SupplierKey, supplier_descriptor


supplier_config = {
    "name": TAG,
    "error": {},
    "cat": {
        "kind": "",
        "path": "",
    },
    "grp": {
        "kind": "",
        "path": "",
        "transform": {},
    },
    "source_descriptor": supplier_descriptor,
    "to_own": supplier_to_own,
}

asb_config = supplier_config


__all__ = [
    "SUPPLIER_FIELDS",
    "SupplierKey",
    "TAG",
    "asb_config",
    "supplier_config",
    "supplier_descriptor",
    "supplier_to_own",
]
