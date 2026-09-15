from __future__ import annotations

from typing import TYPE_CHECKING

from ...response_kinds import ResponseKind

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
        "flag_path": "$.IsError",
        "error_value": True,
        "message_path": "$.ResultMessages",
        "code_path": "$.ErrorCode",
    },
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$[*]",
        },
        ResponseKind.groups: {
            "kind": "groups",
            "path": "$.Data[*]",
            "transform": {
                "kind": "split_field",
                "id_field": "ID",
                "separator": ".",
                "name_field": "Name",
                "strip_name": True,
            },
            # ERC's groups feed omits this known category. Remove the inline
            # correction when the feed or an application-owned correction table supplies it.
            "extra_rows": [
                ["102", "13", "01", "03", "Офісні програми для дому / малого офісу"],
            ],
            "sort_by_code": True,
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

