"""
Generic supplier response parsing and catalog conversion engine.

This module receives already loaded Python data. JSON/XML loading belongs to the
request or file layer. Supplier-specific paths, error formats, field descriptors,
and mapping rules live in supplier config modules.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Callable, Literal, Mapping

import jsonpath

from local_utils import apply_cvt_dict_to_dicts, map_dic_to_dic


RequestType = Literal["grp", "cat"]


class SupplierParseError(Exception):
    pass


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
            _raise_supplier_error(config, "; ".join(messages))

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
