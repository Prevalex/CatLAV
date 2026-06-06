from __future__ import annotations

from .mapping import muk_to_own
from .schema import MUK_FIELDS, TAG, MukKey, muk_descriptor

muk_config = {
    "name": "MUK",
    "error": {
        "message_list_path": "$[*]",
    },
    "cat": {
        "kind": "items",
        "path": "$.TOVAR[*]",
    },
    "grp": {
        "kind": "groups",
        "path": "$.KOD1",
        "transform": {
            "kind": "two_level_dict",
            "name_field": "NAME",
            "children_field": "KOD2",
        },
    },
    "source_descriptor": muk_descriptor,
    "to_own": muk_to_own,
}


supplier_config = muk_config


__all__ = [
    "MUK_FIELDS",
    "MukKey",
    "TAG",
    "muk_config",
    "muk_descriptor",
    "muk_to_own",
    "supplier_config",
]
