from __future__ import annotations

from .mapping import erc_to_own
from .schema import ERC_FIELDS, TAG, ErcKey, erc_descriptor


erc_config = {
    "name": "ERC",
    "error": {
        "flag_path": "$.IsError",
        "error_value": True,
        "message_path": "$.ResultMessages",
        "code_path": "$.ErrorCode",
    },
    "cat": {
        "kind": "items",
        "path": "$[*]",
    },
    "grp": {
        "kind": "groups",
        "path": "$.Data[*]",
        "transform": {
            "kind": "split_field",
            "id_field": "ID",
            "separator": ".",
            "name_field": "Name",
            "strip_name": True,
        },
        # Temporary data correction. Later this should come from an external CSV.
        "extra_rows": [
            ["102", "13", "01", "03", "Офісні програми для дому / малого офісу"],
        ],
        "sort_by_code": True,
    },
    "source_descriptor": erc_descriptor,
    "to_own": erc_to_own,
}


supplier_config = erc_config


__all__ = [
    "ERC_FIELDS",
    "ErcKey",
    "TAG",
    "erc_config",
    "erc_descriptor",
    "erc_to_own",
    "supplier_config",
]
