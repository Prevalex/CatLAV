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
        "url": "{asb_catalog_url}",
        "response_format": "xml",
        "params": {
            "USERNAME": "{asbis_user}",
            "PASSWORD": "{asbis_pass}",
        },
        "required_variables": ("asbis_user", "asbis_pass", "asb_catalog_url"),
        "timeout": 120,
    },
    #"extended": {
    #    "response_kind": ResponseKind.extended,
    #    "source": "http",
    #    "method": "GET",
    #    "url": "{asb_extended_url}",
    #    "response_format": "xml",
    #    "params": {
    #        "USERNAME": "{asbis_user}",
    #        "PASSWORD": "{asbis_pass}",
    #    },
    #    "required_variables": ("asbis_user", "asbis_pass", "asb_extended_url"),
    #    "timeout": 120,
    #},
}
