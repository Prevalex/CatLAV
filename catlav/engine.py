"""
Generic supplier response loading, parsing, and catalog conversion engine.

Supplier-specific request rules, response paths, error formats, field
descriptors, and mapping rules live in supplier config modules.
"""

from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any, Callable, Literal, Mapping, Protocol, cast

import jsonpath
import xmltodict

from .utils import apply_cvt_dict_to_dicts, map_dic_to_dic


RequestType = Literal["grp", "cat"]
ResponseFormat = Literal["json", "xml", "text", "bytes"]

__all__ = [
    "RequestContext",
    "SupplierParseError",
    "SupplierRequestError",
    "convert_products_to_own",
    "fetch_and_parse_response",
    "fetch_catalog_to_own",
    "fetch_response",
    "parse_catalog_to_own",
    "parse_response",
    "validate_response",
]


class HttpResponse(Protocol):
    text: str
    content: bytes

    def raise_for_status(self) -> None: ...


class HttpClient(Protocol):
    def request(self, method: str, url: str, **kwargs: Any) -> HttpResponse: ...


class SupplierParseError(Exception):
    pass


class SupplierRequestError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class RequestContext:
    """
    Runtime values used to resolve a configured supplier request.

    `variables` normally contains credentials loaded by the application from
    environment variables or another secret store. The library does not read
    `.env` files and does not keep credentials in supplier configs.
    """

    variables: Mapping[str, Any]
    warehouse: str | None = None
    now: datetime | None = None


def _require_request_variables(
    request_config: Mapping[str, Any],
    variables: Mapping[str, Any],
    supplier_name: str,
) -> None:
    missing = [
        name
        for name in request_config.get("required_variables", ())
        if variables.get(name) in (None, "")
    ]
    if missing:
        raise SupplierRequestError(
            f"{supplier_name}: отсутствуют параметры запроса: {', '.join(missing)}."
        )


def _format_request_value(value: Any, variables: Mapping[str, Any]) -> Any:
    if isinstance(value, str):
        try:
            return value.format_map(variables)
        except KeyError as exc:
            raise SupplierRequestError(
                f"Не задан параметр шаблона запроса: {exc.args[0]}."
            ) from exc
    if isinstance(value, dict):
        return {
            key: _format_request_value(item, variables)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_format_request_value(item, variables) for item in value]
    if isinstance(value, tuple):
        return tuple(_format_request_value(item, variables) for item in value)
    return value


def _prepare_request(
    request_config: Mapping[str, Any],
    context: RequestContext,
    supplier_name: str,
) -> dict[str, Any]:
    variables = dict(context.variables)
    _require_request_variables(request_config, variables, supplier_name)

    prepare_variables = request_config.get("prepare_variables")
    if prepare_variables is not None:
        if not callable(prepare_variables):
            raise SupplierRequestError(
                f"{supplier_name}: prepare_variables должен быть callable."
            )
        prepared_variables = prepare_variables(context)
        if not isinstance(prepared_variables, Mapping):
            raise SupplierRequestError(
                f"{supplier_name}: prepare_variables должен вернуть Mapping."
            )
        variables.update(prepared_variables)

    return {
        key: _format_request_value(deepcopy(value), variables)
        for key, value in request_config.items()
        if key not in {"prepare_variables", "required_variables"}
    }


def _decode_response(response: HttpResponse, response_format: ResponseFormat) -> Any:
    if response_format == "json":
        try:
            return json.loads(response.text)
        except json.JSONDecodeError as exc:
            raise SupplierRequestError("Ответ сервера не является корректным JSON.") from exc
    if response_format == "xml":
        try:
            return xmltodict.parse(response.text)
        except Exception as exc:
            raise SupplierRequestError("Ответ сервера не является корректным XML.") from exc
    if response_format == "text":
        return response.text
    if response_format == "bytes":
        return response.content
    raise SupplierRequestError(f"Неизвестный формат ответа: {response_format!r}.")


def fetch_response(
    rq_typ: str,
    supplier_config: Mapping[str, Any],
    *,
    variables: Mapping[str, Any] | None = None,
    warehouse: str | None = None,
    now: datetime | None = None,
    timeout: float | None = None,
    client: HttpClient | None = None,
) -> Any:
    """
    Fetch and decode one supplier response using request rules from its config.

    Args:
        rq_typ: Configured request type, for example "cat", "grp", "cur", or "ext".
        supplier_config: Supplier config containing a top-level `requests` mapping.
        variables: Runtime template values, usually credentials from a secret store.
        warehouse: Optional warehouse identifier used by dynamic request builders.
        now: Optional timestamp override, useful for deterministic tests.
        timeout: Optional timeout override in seconds.
        client: Optional requests-compatible HTTP client used for testing or pooling.

    Returns:
        Decoded Python data for JSON/XML responses, text, or bytes according to
        the configured response format.

    Raises:
        SupplierRequestError: If request configuration, credentials, transport,
        HTTP status, or response decoding fails.
    """
    supplier_name = str(supplier_config.get("name", "supplier"))
    requests_config = supplier_config.get("requests")
    if not isinstance(requests_config, Mapping):
        raise SupplierRequestError(f"{supplier_name}: запросы поставщика не настроены.")

    request_config = requests_config.get(rq_typ)
    if request_config is None:
        raise SupplierRequestError(
            f"{supplier_name}: тип запроса {rq_typ!r} не настроен."
        )
    if not isinstance(request_config, Mapping):
        raise SupplierRequestError(
            f"{supplier_name}: конфигурация запроса {rq_typ!r} должна быть Mapping."
        )

    prepared = _prepare_request(
        request_config,
        RequestContext(
            variables=variables or {},
            warehouse=warehouse,
            now=now,
        ),
        supplier_name,
    )

    if prepared.get("source", "http") != "http":
        raise SupplierRequestError(
            f"{supplier_name}: источник {prepared.get('source')!r} пока не поддерживается."
        )

    method = str(prepared.get("method", "GET")).upper()
    url = prepared.get("url")
    if not isinstance(url, str) or not url:
        raise SupplierRequestError(f"{supplier_name}: не задан URL запроса {rq_typ!r}.")

    response_format = prepared.get("response_format", "json")
    effective_timeout = timeout or prepared.get("timeout", 120)
    kwargs = {
        key: prepared[key]
        for key in ("params", "data", "json", "headers")
        if prepared.get(key) is not None
    }
    kwargs["timeout"] = effective_timeout

    request_client = client
    if request_client is None:
        try:
            import requests
        except ImportError as exc:
            raise SupplierRequestError(
                "Для HTTP-запросов требуется пакет requests."
            ) from exc
        request_client = cast(HttpClient, requests)

    try:
        response = request_client.request(method, url, **kwargs)
        response.raise_for_status()
    except Exception as exc:
        raise SupplierRequestError(
            f"{supplier_name}: HTTP-запрос {rq_typ!r} завершился ошибкой: {exc}"
        ) from exc

    return _decode_response(response, response_format)


def fetch_and_parse_response(
    rq_typ: RequestType,
    supplier_config: dict[str, Any],
    **fetch_kwargs: Any,
) -> list[Any]:
    """
    Fetch a configured catalog/group response and parse its supplier structure.

    Keyword arguments are forwarded to `fetch_response`.
    """
    data = fetch_response(rq_typ, supplier_config, **fetch_kwargs)
    return parse_response(data, rq_typ, supplier_config)


def fetch_catalog_to_own(
    supplier_config: dict[str, Any],
    **fetch_kwargs: Any,
) -> list[dict[str, Any]]:
    """
    Fetch a configured product catalog and convert it to the own catalog format.

    Keyword arguments are forwarded to `fetch_response`.
    """
    data = fetch_response("cat", supplier_config, **fetch_kwargs)
    return parse_catalog_to_own(data, supplier_config)


def _first_match(data: Any, path: str, default: Any = None) -> Any:
    matches = jsonpath.findall(path, data)
    if not matches:
        return default
    return matches[0]


def _raise_supplier_error(config: dict[str, Any], message: Any, code: Any = None) -> None:
    details = f'Ответ: "{message}"'
    if code is not None:
        details += f"\n  Код ответа: {code}"
    raise SupplierParseError(f"{config['name']}: {details}")


def _ensure_success_response(data: Any, config: dict[str, Any]) -> None:
    error_schema = config.get("error")
    if not error_schema:
        return

    if "message_list_path" in error_schema:
        messages = jsonpath.findall(error_schema["message_list_path"], data)
        if messages and all(isinstance(message, str) for message in messages):
            _raise_supplier_error(config, "; ".join(str(message) for message in messages))

    if "flag_path" in error_schema:
        flag = _first_match(data, error_schema["flag_path"])
        if flag == error_schema["error_value"]:
            message = _first_match(data, error_schema["message_path"], "Unknown error")
            code = _first_match(data, error_schema["code_path"])
            _raise_supplier_error(config, message, code)

    if "status_path" in error_schema:
        status = _first_match(data, error_schema["status_path"])
        if status is not None and status != error_schema["ok_value"]:
            message = _first_match(data, error_schema["message_path"], "Unknown error")
            _raise_supplier_error(config, message, status)


def validate_response(data: Any, supplier_config: dict[str, Any]) -> None:
    """Raise :class:`SupplierParseError` when a decoded response reports an error.

    This is useful for configured request types such as ``cur`` and ``ext``
    which have transport rules but no catalog/group parsing schema.
    """
    _ensure_success_response(data, supplier_config)


def _require_dict(value: Any, config: dict[str, Any], entity_name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise SupplierParseError(
            f"{config['name']}: ожидался словарь {entity_name}. Получен: {type(value)}"
        )
    return value


def _append_items(result: list[dict[str, Any]], value: Any, config: dict[str, Any]) -> None:
    if isinstance(value, dict):
        result.append(value)
        return

    if isinstance(value, list):
        for item in value:
            result.append(_require_dict(item, config, "товара"))
        return

    raise SupplierParseError(
        f"{config['name']}: ожидался словарь товара или список товаров. Получен: {type(value)}"
    )


def _parse_items(data: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for match in jsonpath.findall(schema["path"], data):
        _append_items(items, match, config)

    if not items:
        raise SupplierParseError(f"{config['name']}: ответ сервера не похож на список товаров.")

    return items


def _transform_split_field(item: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[Any]:
    item = _require_dict(item, config, "категории")
    category_id = item[schema["id_field"]]
    name = item[schema["name_field"]]
    if schema.get("strip_name") and isinstance(name, str):
        name = name.strip()

    return str(category_id).split(schema["separator"]) + [name]


def _transform_fields(item: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[Any]:
    item = _require_dict(item, config, "категории")
    return [item[field] for field in schema["fields"]]


def _transform_two_level_dict(root: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[list[Any]]:
    root = _require_dict(root, config, "корневых категорий")
    rows: list[list[Any]] = []

    for parent_id, parent in root.items():
        parent = _require_dict(parent, config, "категории")
        rows.append([parent_id, parent[schema["name_field"]]])

        children = parent.get(schema["children_field"], {})
        if children is None:
            children = {}
        if not isinstance(children, dict):
            raise SupplierParseError(
                f"{config['name']}: ожидался словарь дочерних категорий. Получен: {type(children)}"
            )

        for child_id, child in children.items():
            child = _require_dict(child, config, "дочерней категории")
            rows.append([parent_id, child_id, child[schema["name_field"]]])

    return rows


def _parse_groups(data: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[list[Any]]:
    matches = jsonpath.findall(schema["path"], data)
    if not matches:
        raise SupplierParseError(f"{config['name']}: ответ сервера не похож на список категорий.")

    transform = schema["transform"]
    kind = transform["kind"]

    if kind == "split_field":
        rows = [_transform_split_field(match, transform, config) for match in matches]
    elif kind == "fields":
        rows = [_transform_fields(match, transform, config) for match in matches]
    elif kind == "two_level_dict":
        if len(matches) != 1:
            raise SupplierParseError(f"{config['name']}: ожидался один корневой словарь категорий.")
        rows = _transform_two_level_dict(matches[0], transform, config)
    else:
        raise SupplierParseError(f"{config['name']}: неизвестный тип преобразования {kind!r}.")

    rows.extend(schema.get("extra_rows", []))
    if schema.get("sort_by_code"):
        rows.sort(key=lambda row: ".".join(str(part) for part in row[:-1]))

    return rows


def parse_response(data: Any, rq_typ: RequestType, supplier_config: dict[str, Any]) -> list[Any]:
    """
    Parse an already loaded supplier response into a normalized intermediate view.

    Args:
        data: Server response already loaded as Python data.
        rq_typ: Request type: "cat" for products, "grp" for category/group rows.
        supplier_config: Supplier config with error schema and request-type schema.

    Returns:
        For "cat": a list of supplier product dictionaries.
        For "grp": a list of category/group rows.

    Raises:
        SupplierParseError: If the supplier response is an error, the request type
        is unsupported, or the response shape does not match the config.
    """
    _ensure_success_response(data, supplier_config)

    schema = supplier_config.get(rq_typ)
    if schema is None:
        raise SupplierParseError(
            f"{supplier_config['name']}: тип запроса {rq_typ!r} не поддерживается."
        )

    kind = schema["kind"]
    if kind == "items":
        return _parse_items(data, schema, supplier_config)
    if kind == "groups":
        return _parse_groups(data, schema, supplier_config)

    raise SupplierParseError(f"{supplier_config['name']}: неизвестная схема {kind!r}.")


def _key_to_str(key: Any) -> str:
    if isinstance(key, StrEnum):
        return key.value
    return str(key)


def _stringify_keys(dic: Mapping[Any, Any]) -> dict[str, Any]:
    return {_key_to_str(key): value for key, value in dic.items()}


def convert_products_to_own(
    products: list[dict[str, Any]],
    source_descriptor: Any,
    mapping: Mapping[Any, Callable[[Mapping[str, Any]], Any]],
) -> list[dict[str, Any]]:
    """
    Convert parsed supplier product dictionaries to the own catalog format.

    Args:
        products: Parsed supplier products, usually returned by
            `parse_response(data, "cat", supplier_config)`.
        source_descriptor: ProductDescriptor-like object that provides source
            field type conversion functions through `dict_view()`.
        mapping: Mapping from own-catalog keys to callables that compute values
            from one typed supplier product dictionary.

    Returns:
        A new list of own-catalog product dictionaries with plain string keys.
        Input product dictionaries are copied before type conversion.
    """
    typed_products = [product.copy() for product in products]
    type_map = source_descriptor.dict_view(key="key", value="fun")
    apply_cvt_dict_to_dicts(typed_products, type_map)

    return [
        _stringify_keys(map_dic_to_dic(product, mapping))
        for product in typed_products
    ]


def parse_catalog_to_own(data: Any, supplier_config: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Parse an already loaded supplier catalog response and convert it to own format.

    Args:
        data: Server catalog response already loaded as Python data.
        supplier_config: Supplier config that includes `cat`, `source_descriptor`,
            and `to_own` entries.

    Returns:
        A list of own-catalog product dictionaries.

    Raises:
        SupplierParseError: If catalog parsing fails or the supplier config does
        not define conversion to own format.
    """
    source_descriptor = supplier_config.get("source_descriptor")
    mapping = supplier_config.get("to_own")

    if source_descriptor is None or mapping is None:
        raise SupplierParseError(
            f"{supplier_config['name']}: не настроено преобразование каталога в own."
        )

    products = parse_response(data, "cat", supplier_config)
    return convert_products_to_own(products, source_descriptor, mapping)
