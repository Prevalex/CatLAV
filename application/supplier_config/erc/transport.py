from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from catlav import RequestRule


REQUESTS: dict[str, RequestRule] = {
    "catalog": {
        "response_kind": "catalog",
        "source": "http",
        "method": "POST",
        "url": "https://connect.erc.ua/connectservice/api/specprice/DoExport",
        "response_format": "json",
        "data": {
            "Email": "{erc_email}",
            "Pass": "{erc_pass}",
            "lang": "ua-uk",
            "IsJson": 1,
            "Infotype": 6,
        },
        "required_variables": ("erc_email", "erc_pass"),
        "timeout": 120,
    },
    "currency": {
        "response_kind": "currency",
        "source": "http",
        "method": "POST",
        "url": "https://connect.erc.ua/connectservice/api/specprice/DoExport",
        "response_format": "json",
        "data": {
            "Email": "{erc_email}",
            "Pass": "{erc_pass}",
            "lang": "ua-uk",
            "IsJson": 1,
            "Infotype": 7,
        },
        "required_variables": ("erc_email", "erc_pass"),
        "timeout": 120,
    },
    "groups": {
        "response_kind": "groups",
        "source": "http",
        "method": "POST",
        "url": "https://connect.erc.ua/connectservice/api/SpecPrice/GetCategories",
        "response_format": "json",
        "data": {
            "Email": "{erc_email}",
            "Pass": "{erc_pass}",
            "lang": "ua-uk",
            "IsJson": 1,
        },
        "required_variables": ("erc_email", "erc_pass"),
        "timeout": 120,
    },
}
