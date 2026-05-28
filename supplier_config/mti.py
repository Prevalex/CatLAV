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
}
