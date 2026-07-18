REQUESTS = {
    "cat": {
        "source": "http",
        "method": "POST",
        "url": "https://api.muk.ua/{muk_sid}/JSON/PRICE",
        "response_format": "json",
        "required_variables": ("muk_sid",),
        "timeout": 120,
    },
    "cur": {
        "source": "http",
        "method": "POST",
        "url": "https://api.muk.ua/{muk_sid}/JSON/CURRENCY",
        "response_format": "json",
        "params": {"LIMIT": 1},
        "required_variables": ("muk_sid",),
        "timeout": 120,
    },
    "grp": {
        "source": "http",
        "method": "POST",
        "url": "https://api.muk.ua/{muk_sid}/JSON/CATEGORY",
        "response_format": "json",
        "required_variables": ("muk_sid",),
        "timeout": 120,
    },
}
