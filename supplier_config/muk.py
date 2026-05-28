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
}
