"""DEPS connection lifecycle and complete catalog download over single-request CatLAV calls."""

from __future__ import annotations

from contextlib import ExitStack
from typing import Any, Mapping

from catlav import (
    SupplierParseError,
    SupplierRequestError,
    fetch_response,
    parse_response,
    validate_response,
)

from catlav_recat_config.catalog_config.request_ids import RequestId
from catlav_recat_config.catalog_config.response_kinds import ResponseKind

from . import supplier_config
from .transport import PAGE_SIZE


def _pagination_number(pagination: dict[str, Any], name: str, offset: int) -> int:
    value = pagination.get(name)
    if not isinstance(value, int) or isinstance(value, bool):
        raise SupplierParseError(
            f"deps: catalog offset={offset}: pagination.{name} должен быть целым числом."
        )
    return value


def _collect_catalog(
    variables: dict[str, Any], *, client: Any, timeout: float | None
) -> list[dict[str, Any]]:
    products: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    offset = 0
    requested_limit = PAGE_SIZE
    total: int | None = None

    while total is None or offset < total:
        try:
            data = fetch_response(
                RequestId.catalog,
                supplier_config,
                variables={
                    **variables,
                    "deps_limitstart": offset,
                    "deps_limit": requested_limit,
                },
                client=client,
                timeout=timeout,
            )
            validate_response(data, supplier_config)
        except (SupplierRequestError, SupplierParseError) as exc:
            exc.add_note(f"deps: ошибка страницы catalog offset={offset}.")
            raise
        result = data.get("result") if isinstance(data, dict) else None
        if not isinstance(result, dict):
            raise SupplierParseError(f"deps: catalog offset={offset}: нет result с pagination.")
        pagination = result.get("pagination")
        if not isinstance(pagination, dict):
            raise SupplierParseError(f"deps: catalog offset={offset}: нет pagination.")

        start, limit, page_total = (
            _pagination_number(pagination, name, offset)
            for name in ("limitstart", "limit", "total")
        )
        if start != offset or not 1 <= limit <= PAGE_SIZE or page_total < offset:
            raise SupplierParseError(
                f"deps: catalog offset={offset}: неверная pagination "
                f"(limitstart={start}, limit={limit}, total={page_total})."
            )
        if total is None:
            total = page_total
        elif page_total != total:
            raise SupplierParseError(
                f"deps: catalog offset={offset}: total изменился с {total} на {page_total}."
            )

        raw_products = result.get("products")
        expected_count = min(requested_limit, limit, total - offset)
        if not isinstance(raw_products, list) or len(raw_products) != expected_count:
            raise SupplierParseError(
                f"deps: catalog offset={offset}: неполная или некорректная страница товаров."
            )
        if any(not isinstance(item, dict) for item in raw_products):
            raise SupplierParseError(f"deps: catalog offset={offset}: неверные записи товаров.")
        # An explicitly empty whole catalog is complete; an empty intermediate page is not.
        if total == 0:
            return []
        page = parse_response(data, ResponseKind.catalog, supplier_config)
        if len(page) != expected_count:
            raise SupplierParseError(f"deps: catalog offset={offset}: неверные записи товаров.")
        for product in page:
            product_id = product.get("product_id")
            if isinstance(product_id, bool) or not isinstance(product_id, (int, str)):
                raise SupplierParseError(f"deps: catalog offset={offset}: неверный product_id.")
            key = str(product_id)
            if not key or key in seen_ids:
                raise SupplierParseError(
                    f"deps: catalog offset={offset}: пустой или повторный product_id; "
                    "проверьте, применяется ли args[limitstart]."
                )
            seen_ids.add(key)
        products.extend(page)
        offset += len(page)
        requested_limit = limit

    return products


def fetch_catalog(
    variables: Mapping[str, Any], *, client: Any = None, timeout: float | None = None
) -> list[dict[str, Any]]:
    """Open a DEPS connection, collect every catalog page, and close the connection.

    ``variables`` must contain ``deps_api_url`` (the complete endpoint URL) and
    ``deps_auth_code`` (the supplier-issued code without ``Basic`` or the
    documentation's surrounding percent-sign placeholders).
    The token is obtained anew and kept only in this call. Input variables and
    supplier records are not modified; the result contains unmapped supplier dictionaries.

    The first synchronous page request asks for 50 products; subsequent requests
    use the server's ``pagination.limit`` as ``args[limit]``. The supported limit
    is 1..50. Pagination must report the requested offset, a stable total, and a
    complete page with unique product IDs. An explicit total of zero returns an
    empty list. No partial catalog is returned on a request, parse, or
    connection-close failure.

    Raises ``SupplierRequestError`` for transport/configuration failures and
    ``SupplierParseError`` for supplier errors or an inconsistent response. After
    acquiring a token, closing is attempted even on failure; a close failure
    never replaces an earlier exception. ``timeout`` applies to each request.
    A supplied requests-compatible ``client`` stays open; otherwise this function
    owns a temporary requests session. No secrets are loaded or persisted here.
    """
    with ExitStack() as stack:
        if client is None:
            import requests

            client = stack.enter_context(requests.Session())
        runtime_variables = dict(variables)
        opened = fetch_response(
            RequestId.open_connection,
            supplier_config,
            variables=runtime_variables,
            client=client,
            timeout=timeout,
        )
        validate_response(opened, supplier_config)
        token = opened.get("result") if isinstance(opened, dict) else None
        if not isinstance(token, str) or not token.strip():
            raise SupplierParseError("deps: open_connection не вернул непустой токен в result.")
        runtime_variables["deps_token"] = token

        primary_error: BaseException | None = None
        try:
            return _collect_catalog(runtime_variables, client=client, timeout=timeout)
        except BaseException as exc:
            primary_error = exc
            raise
        finally:
            try:
                closed = fetch_response(
                    RequestId.close_connection,
                    supplier_config,
                    variables=runtime_variables,
                    client=client,
                    timeout=timeout,
                )
                validate_response(closed, supplier_config)
            except Exception:
                if primary_error is None:
                    raise
                primary_error.add_note("deps: закрытие соединения после ошибки также не удалось.")
