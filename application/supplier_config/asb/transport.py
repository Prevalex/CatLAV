from __future__ import annotations

from typing import TYPE_CHECKING

from application.response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestRule


REQUESTS: dict[str, RequestRule] = {
    "catalog": {
        "response_kind": ResponseKind.catalog,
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
    #    "response_kind": ResponseKind.extended,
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
