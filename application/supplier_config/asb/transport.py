REQUESTS = {
    "catalog": {
        "response_kind": "catalog",
        "source": "http",
        "method": "GET",
        "url": "https://services.it4profit.com/product/ru/508/PriceAvail.xml",
        "response_format": "xml",
        "params": {
            "USERNAME": "{asbis_user}",
            "PASSWORD": "{asbis_pass}",
        },
        "required_variables": ("asbis_user", "asbis_pass"),
        "timeout": 120,
    },
    #"extended": {
    #    "response_kind": "extended",
    #    "source": "http",
    #    "method": "GET",
    #    "url": "https://services.it4profit.com/product/ru/508/ProductList.xml",
    #    "response_format": "xml",
    #    "params": {
    #        "USERNAME": "{asbis_user}",
    #        "PASSWORD": "{asbis_pass}",
    #    },
    #    "required_variables": ("asbis_user", "asbis_pass"),
    #    "timeout": 120,
    #},
}
