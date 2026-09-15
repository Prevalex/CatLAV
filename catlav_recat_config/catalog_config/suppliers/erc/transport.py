from __future__ import annotations

from typing import TYPE_CHECKING

from ...request_ids import RequestId
from ...response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestRule


REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "POST",
        "url": "{erc_catalog_url}",
        "response_format": "json",
        "data": {
            "Email": "{erc_email}",
            "Pass": "{erc_pass}",
            "lang": "ua-uk",
            "IsJson": 1,
            "Infotype": 6,
        },
        "required_variables": ("erc_email", "erc_pass", "erc_catalog_url"),
        "timeout": 120,
    },
    RequestId.currency: {
        "response_kind": ResponseKind.rate,
        "source": "http",
        "method": "POST",
        "url": "{erc_currency_url}",
        "response_format": "json",
        "data": {
            "Email": "{erc_email}",
            "Pass": "{erc_pass}",
            "lang": "ua-uk",
            "IsJson": 1,
            "Infotype": 7,
        },
        "required_variables": ("erc_email", "erc_pass", "erc_currency_url"),
        "timeout": 120,
    },
    RequestId.groups: {
        "response_kind": ResponseKind.groups,
        "source": "http",
        "method": "POST",
        "url": "{erc_groups_url}",
        "response_format": "json",
        "data": {
            "Email": "{erc_email}",
            "Pass": "{erc_pass}",
            "lang": "ua-uk",
            "IsJson": 1,
        },
        "required_variables": ("erc_email", "erc_pass", "erc_groups_url"),
        "timeout": 120,
    },
}

