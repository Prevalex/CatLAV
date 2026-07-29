from __future__ import annotations

from typing import TYPE_CHECKING

from application.response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestRule


REQUESTS: dict[str, RequestRule] = {
    "catalog": {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "POST",
        "url": "https://api.muk.ua/{muk_sid}/JSON/PRICE",
        "response_format": "json",
        "required_variables": ("muk_sid",),
        "timeout": 120,
    },
    "currency": {
        "response_kind": ResponseKind.rate,
        "source": "http",
        "method": "POST",
        "url": "https://api.muk.ua/{muk_sid}/JSON/CURRENCY",
        "response_format": "json",
        "params": {"LIMIT": 1},
        "required_variables": ("muk_sid",),
        "timeout": 120,
    },
    "groups": {
        "response_kind": ResponseKind.groups,
        "source": "http",
        "method": "POST",
        "url": "https://api.muk.ua/{muk_sid}/JSON/CATEGORY",
        "response_format": "json",
        "required_variables": ("muk_sid",),
        "timeout": 120,
    },
}
