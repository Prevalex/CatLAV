"""Supplier parser configs for supplier.parse_response()."""

ERC_ERROR = {
    "flag_path": "$.IsError",
    "error_value": True,
    "message_path": "$.ResultMessages",
    "code_path": "$.ErrorCode",
}


MTI_ERROR = {
    "status_path": "$.response.status",
    "ok_value": "1",
    "message_path": "$.response.error",
}


MUK_ERROR = {
    "message_list_path": "$[*]",
}


erc_config = {
    "name": "ERC",
    "error": ERC_ERROR,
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
}


mti_config = {
    "name": "MTI",
    "error": MTI_ERROR,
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
}


muk_config = {
    "name": "MUK",
    "error": MUK_ERROR,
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
}


asb_config = {
    "name": "ASB",
    # ASB request errors are handled at the requests layer, not inside catalog JSON.
    "error": None,
    "cat": {
        "kind": "items",
        "path": "$.CONTENT.PRICES.PRICE[*]",
    },
    "grp": None,
}


supplier_configs = {
    "erc": erc_config,
    "mti": mti_config,
    "muk": muk_config,
    "asb": asb_config,
}
