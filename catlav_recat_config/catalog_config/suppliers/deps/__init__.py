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
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": '$["prod_list"][*]',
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

