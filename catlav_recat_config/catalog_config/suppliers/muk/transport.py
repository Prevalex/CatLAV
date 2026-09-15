from __future__ import annotations

from typing import TYPE_CHECKING, Any, Mapping

from ...request_ids import RequestId
from ...response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestContext, RequestRule


def _prepare_url_variable(
    context: RequestContext,
    variable_name: str,
) -> Mapping[str, Any]:
    """Resolve the MUK session placeholder inside private URL templates."""
    return {
        variable_name: str(context.variables[variable_name]).format_map(
            context.variables
        )
    }


def prepare_catalog_url(context: RequestContext) -> Mapping[str, Any]:
    return _prepare_url_variable(context, "muk_catalog_url")


def prepare_currency_url(context: RequestContext) -> Mapping[str, Any]:
    return _prepare_url_variable(context, "muk_currency_url")


def prepare_groups_url(context: RequestContext) -> Mapping[str, Any]:
    return _prepare_url_variable(context, "muk_groups_url")


REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "POST",
        "url": "{muk_catalog_url}",
        "response_format": "json",
        "required_variables": ("muk_sid", "muk_catalog_url"),
        "prepare_variables": prepare_catalog_url,
        "timeout": 120,
    },
    RequestId.currency: {
        "response_kind": ResponseKind.rate,
        "source": "http",
        "method": "POST",
        "url": "{muk_currency_url}",
        "response_format": "json",
        "params": {"LIMIT": 1},
        "required_variables": ("muk_sid", "muk_currency_url"),
        "prepare_variables": prepare_currency_url,
        "timeout": 120,
    },
    RequestId.groups: {
        "response_kind": ResponseKind.groups,
        "source": "http",
        "method": "POST",
        "url": "{muk_groups_url}",
        "response_format": "json",
        "required_variables": ("muk_sid", "muk_groups_url"),
        "prepare_variables": prepare_groups_url,
        "timeout": 120,
    },
}

