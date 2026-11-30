from __future__ import annotations

from typing import TYPE_CHECKING, Any, Mapping

from catlav import SupplierRequestError

from catlav_recat_config.catalog_config.request_ids import RequestId
from catlav_recat_config.catalog_config.response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestContext, RequestRule


PAGE_SIZE = 50


def prepare_catalog_variables(context: RequestContext) -> Mapping[str, Any]:
    """Default the product offset and page limit; reject invalid pagination input."""
    offset = context.variables.get("deps_limitstart", 0)
    if isinstance(offset, str) and offset.isascii() and offset.isdecimal():
        offset = int(offset)
    if type(offset) is not int or offset < 0:
        raise SupplierRequestError("deps: deps_limitstart должен быть целым числом >= 0.")
    limit = context.variables.get("deps_limit", PAGE_SIZE)
    if isinstance(limit, str) and limit.isascii() and limit.isdecimal():
        limit = int(limit)
    if type(limit) is not int or not 1 <= limit <= PAGE_SIZE:
        raise SupplierRequestError(
            f"deps: deps_limit должен быть целым числом от 1 до {PAGE_SIZE}."
        )
    return {"deps_limitstart": offset, "deps_limit": limit}


REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.open_connection: {
        "response_kind": ResponseKind.connection,
        "source": "http",
        "method": "POST",
        "url": "{deps_api_url}",
        "response_format": "json",
        "headers": {"Authorization": "Basic {deps_auth_code}"},
        "data": {"section": "connection", "task": "open"},
        "required_variables": ("deps_api_url", "deps_auth_code"),
    },
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "POST",
        "url": "{deps_api_url}",
        "response_format": "json",
        "headers": {"Authorization": "Bearer {deps_token}"},
        "data": {
            "section": "product",
            "task": "list",
            "args[limit]": "{deps_limit}",
            "args[limitstart]": "{deps_limitstart}",
        },
        "required_variables": ("deps_api_url", "deps_token"),
        "prepare_variables": prepare_catalog_variables,
    },
    RequestId.groups: {
        "response_kind": ResponseKind.groups,
        "source": "http",
        "method": "POST",
        "url": "{deps_api_url}",
        "response_format": "json",
        "headers": {"Authorization": "Bearer {deps_token}"},
        "data": {"section": "category", "task": "tree"},
        "required_variables": ("deps_api_url", "deps_token"),
    },
    RequestId.vendors: {
        "response_kind": ResponseKind.vendors,
        "source": "http",
        "method": "POST",
        "url": "{deps_api_url}",
        "response_format": "json",
        "headers": {"Authorization": "Bearer {deps_token}"},
        "data": {"section": "manufacturer", "task": "list", "args[limit]": 1000},
        "required_variables": ("deps_api_url", "deps_token"),
    },
    RequestId.close_connection: {
        "response_kind": ResponseKind.connection,
        "source": "http",
        "method": "POST",
        "url": "{deps_api_url}",
        "response_format": "json",
        "headers": {"Authorization": "Bearer {deps_token}"},
        "data": {"section": "connection", "task": "close"},
        "required_variables": ("deps_api_url", "deps_token"),
    },
}
