"""
Group/category parsers based on python-jsonpath.

The supplier-specific knowledge is stored in schemas:
- how to detect an error response;
- where category records are located;
- how to turn a supplier category record into our list representation.

Public functions:
- parse_erc_response(json_response)
- parse_mti_response(json_response)
- parse_muk_response(json_response)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonpath


class GroupError(Exception):
    pass


ERC_SCHEMA = {
    "name": "ERC",
    "error": {
        "flag_path": "$.IsError",
        "error_value": True,
        "message_path": "$.ResultMessages",
        "code_path": "$.ErrorCode",
    },
    "categories_path": "$.Data[*]",
    "transform": {
        "kind": "split_field",
        "id_field": "ID",
        "separator": ".",
        "name_field": "Name",
        "strip_name": True,
    },
    # Temporary data correction. Later this should come from an external CSV.
    "extra_rows": [
        ["102", "13", "01", "03", "Офісні програми для дому / малого офісу"],
    ],
    "sort_by_code": True,
}


MTI_SCHEMA = {
    "name": "MTI",
    "error": {
        "status_path": "$.response.status",
        "ok_value": "1",
        "message_path": "$.response.error",
    },
    "categories_path": "$.root.categorieslist.category[*]",
    "transform": {
        "kind": "fields",
        "fields": ["@parentID", "@id", "#text"],
    },
}


MUK_SCHEMA = {
    "name": "MUK",
    "error": {
        "message_list_path": "$[*]",
    },
    "categories_path": "$.KOD1",
    "transform": {
        "kind": "two_level_dict",
        "name_field": "NAME",
        "children_field": "KOD2",
    },
}


def _remove_trailing_commas(text: str) -> str:
    """Remove JSON trailing commas outside strings."""
    result: list[str] = []
    in_string = False
    escaped = False
    index = 0

    while index < len(text):
        char = text[index]

        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            index += 1
            continue

        if char == ",":
            lookahead = index + 1
            while lookahead < len(text) and text[lookahead] in " \t\r\n":
                lookahead += 1
            if lookahead < len(text) and text[lookahead] in "]}":
                index += 1
                continue

        result.append(char)
        index += 1

    return "".join(result)


def _loads_json_response(json_response: str) -> Any:
    """Load strict JSON, with a fallback for samples that contain trailing commas."""
    try:
        return json.loads(json_response)
    except json.JSONDecodeError:
        return json.loads(_remove_trailing_commas(json_response))


def _first_match(data: Any, path: str, default: Any = None) -> Any:
    """Return the first JSONPath match, or default when there is no match."""
    matches = jsonpath.findall(path, data)
    if not matches:
        return default
    return matches[0]


def _raise_supplier_error(schema: dict[str, Any], message: Any, code: Any = None) -> None:
    details = f'Ответ: "{message}"'
    if code is not None:
        details += f"\n  Код ответа: {code}"
    raise GroupError(f"{schema['name']}: {details}")


def _ensure_success_response(data: Any, schema: dict[str, Any]) -> None:
    """Check supplier error response using the schema description."""
    error_schema = schema["error"]

    if "message_list_path" in error_schema:
        messages = jsonpath.findall(error_schema["message_list_path"], data)
        if messages and all(isinstance(message, str) for message in messages):
            _raise_supplier_error(schema, "; ".join(messages))

    if "flag_path" in error_schema:
        flag = _first_match(data, error_schema["flag_path"])
        if flag == error_schema["error_value"]:
            message = _first_match(data, error_schema["message_path"], "Unknown error")
            code = _first_match(data, error_schema["code_path"])
            _raise_supplier_error(schema, message, code)

    if "status_path" in error_schema:
        status = _first_match(data, error_schema["status_path"])
        if status is not None and status != error_schema["ok_value"]:
            message = _first_match(data, error_schema["message_path"], "Unknown error")
            _raise_supplier_error(schema, message, status)


def _require_dict(value: Any, schema: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise GroupError(f"{schema['name']}: ожидался словарь категории. Получен: {type(value)}")
    return value


def _transform_split_field(item: Any, schema: dict[str, Any]) -> list[str]:
    item = _require_dict(item, schema)
    transform = schema["transform"]

    category_id = item[transform["id_field"]]
    name = item[transform["name_field"]]
    if transform.get("strip_name") and isinstance(name, str):
        name = name.strip()

    return str(category_id).split(transform["separator"]) + [name]


def _transform_fields(item: Any, schema: dict[str, Any]) -> list[Any]:
    item = _require_dict(item, schema)
    return [item[field] for field in schema["transform"]["fields"]]


def _transform_two_level_dict(root: Any, schema: dict[str, Any]) -> list[list[Any]]:
    root = _require_dict(root, schema)
    transform = schema["transform"]
    name_field = transform["name_field"]
    children_field = transform["children_field"]

    rows: list[list[Any]] = []
    for parent_id, parent in root.items():
        parent = _require_dict(parent, schema)
        rows.append([parent_id, parent[name_field]])

        children = parent.get(children_field, {})
        if children is None:
            children = {}
        if not isinstance(children, dict):
            raise GroupError(
                f"{schema['name']}: ожидался словарь дочерних категорий. Получен: {type(children)}"
            )

        for child_id, child in children.items():
            child = _require_dict(child, schema)
            rows.append([parent_id, child_id, child[name_field]])

    return rows


def _parse_group_response(json_response: str, schema: dict[str, Any]) -> list[list[Any]]:
    data = _loads_json_response(json_response)
    _ensure_success_response(data, schema)

    matches = jsonpath.findall(schema["categories_path"], data)
    if not matches:
        raise GroupError(f"{schema['name']}: ответ сервера не похож на список категорий.")

    transform_kind = schema["transform"]["kind"]
    if transform_kind == "split_field":
        rows = [_transform_split_field(match, schema) for match in matches]

    elif transform_kind == "fields":
        rows = [_transform_fields(match, schema) for match in matches]

    elif transform_kind == "two_level_dict":
        if len(matches) != 1:
            raise GroupError(f"{schema['name']}: ожидался один корневой словарь категорий.")
        rows = _transform_two_level_dict(matches[0], schema)

    else:
        raise GroupError(f"{schema['name']}: неизвестный тип преобразования {transform_kind!r}.")

    rows.extend(schema.get("extra_rows", []))
    if schema.get("sort_by_code"):
        rows.sort(key=lambda row: ".".join(str(part) for part in row[:-1]))

    return rows


def parse_erc_response(json_response: str) -> list[list[Any]]:
    """Parse ERC category response."""
    return _parse_group_response(json_response, ERC_SCHEMA)


def parse_mti_response(json_response: str) -> list[list[Any]]:
    """Parse MTI category response."""
    return _parse_group_response(json_response, MTI_SCHEMA)


def parse_muk_response(json_response: str) -> list[list[Any]]:
    """Parse MUK category response."""
    return _parse_group_response(json_response, MUK_SCHEMA)


if __name__ == "__main__":
    erc_groups = parse_erc_response(Path("erc.grp.in.json").read_text(encoding="utf-8"))
    mti_groups = parse_mti_response(Path("mti.grp.in.json").read_text(encoding="utf-8"))
    muk_groups = parse_muk_response(Path("muk.grp.in.json").read_text(encoding="utf-8"))

    Path("ERC_PARSED_GRP.json").write_text(
        json.dumps(erc_groups, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    Path("MTI_PARSED_GRP.json").write_text(
        json.dumps(mti_groups, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    Path("MUK_PARSED_GRP.json").write_text(
        json.dumps(muk_groups, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"ERC groups: {len(erc_groups)}")
    print(f"MTI groups: {len(mti_groups)}")
    print(f"MUK groups: {len(muk_groups)}")
