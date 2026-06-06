from __future__ import annotations

from .mapping import mti_to_own
from .schema import MTI_FIELDS, TAG, MtiKey, mti_descriptor


mti_config = {
    "name": "MTI",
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
    "source_descriptor": mti_descriptor,
    "to_own": mti_to_own,
}


supplier_config = mti_config


__all__ = [
    "MTI_FIELDS",
    "MtiKey",
    "TAG",
    "mti_config",
    "mti_descriptor",
    "mti_to_own",
    "supplier_config",
]
