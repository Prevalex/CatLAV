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
