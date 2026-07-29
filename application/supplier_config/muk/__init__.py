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
        "message_list_path": "$[*]",
    },
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$.TOVAR[*]",
        },
        ResponseKind.groups: {
            "kind": "groups",
            "path": "$.KOD1",
            "transform": {
                "kind": "two_level_dict",
                "name_field": "NAME",
                "children_field": "KOD2",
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
