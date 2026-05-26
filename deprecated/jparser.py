"""
Catalog parsers based on python-jsonpath.

The supplier-specific knowledge is stored in schemas:
- how to detect an error response;
- where product dictionaries are located.

The public functions intentionally mirror parser.py:
- parse_erc_response(json_response)
- parse_mti_response(json_response)
- parse_muk_response(json_response)
- parse_asb_response(json_response)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonpath


class CatError(Exception):
    pass


ERC_SCHEMA = {
    "name": "ERC",
    "error": {
        "flag_path": "$.IsError",
        "error_value": True,
        "message_path": "$.ResultMessages",
        "code_path": "$.ErrorCode",
    },
    "products_path": "$[*]",
}


MTI_SCHEMA = {
    "name": "MTI",
    "error": {
        "status_path": "$.response.status",
        "ok_value": "1",
        "message_path": "$.response.error",
    },
    # For each product group this returns either list[dict] or dict.
    "products_path": "$.response.result.productgroup[*].products.product",
}


MUK_SCHEMA = {
    "name": "MUK",
    "error": {
        "message_list_path": "$[*]",
    },
    "products_path": "$.TOVAR[*]",
}


ASB_SCHEMA = {
    "name": "ASB",
    # ASB request errors are handled at the requests layer, not inside catalog JSON.
    "error": {},
    "products_path": "$.CONTENT.PRICES.PRICE[*]",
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
    raise CatError(f"{schema['name']}: {details}")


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


def _append_products(catalog: list[dict[str, Any]], value: Any) -> None:
    """Normalize JSONPath matches into list[dict]."""
    if isinstance(value, dict):
        catalog.append(value)
        return

    if isinstance(value, list):
        for item in value:
            if not isinstance(item, dict):
                raise CatError(f"Ожидался словарь товара. Получен: {type(item)}")
            catalog.append(item)
        return

    raise CatError(f"Ожидался словарь товара или список товаров. Получен: {type(value)}")


def _parse_catalog_response(json_response: str, schema: dict[str, Any]) -> list[dict[str, Any]]:
    data = _loads_json_response(json_response)
    _ensure_success_response(data, schema)

    catalog: list[dict[str, Any]] = []
    for match in jsonpath.findall(schema["products_path"], data):
        _append_products(catalog, match)

    if not catalog:
        raise CatError(f"{schema['name']}: ответ сервера не похож на каталог товаров.")

    return catalog


def parse_erc_response(json_response: str) -> list[dict[str, Any]]:
    """Parse ERC catalog response and return product dictionaries."""
    return _parse_catalog_response(json_response, ERC_SCHEMA)


def parse_mti_response(json_response: str) -> list[dict[str, Any]]:
    """Parse MTI catalog response and return product dictionaries."""
    return _parse_catalog_response(json_response, MTI_SCHEMA)


def parse_muk_response(json_response: str) -> list[dict[str, Any]]:
    """Parse MUK catalog response and return product dictionaries."""
    return _parse_catalog_response(json_response, MUK_SCHEMA)


def parse_asb_response(json_response: str) -> list[dict[str, Any]]:
    """Parse ASB catalog response and return product dictionaries."""
    return _parse_catalog_response(json_response, ASB_SCHEMA)


if __name__ == "__main__":
    erc_products = parse_erc_response(Path("erc.cat.in.json").read_text(encoding="utf-8"))
    mti_products = parse_mti_response(Path("mti.cat.in.json").read_text(encoding="utf-8"))
    muk_products = parse_muk_response(Path("muk.cat.in.json").read_text(encoding="utf-8"))
    asb_products = parse_asb_response(Path("asb.cat.in.json").read_text(encoding="utf-8"))

    Path("ERC_PARSED_CAT.json").write_text(
        json.dumps(erc_products, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    Path("MTI_PARSED_CAT.json").write_text(
        json.dumps(mti_products, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    Path("MUK_PARSED_CAT.json").write_text(
        json.dumps(muk_products, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    Path("ASB_PARSED_CAT.json").write_text(
        json.dumps(asb_products, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"ERC products: {len(erc_products)}")
    print(f"MTI products: {len(mti_products)}")
    print(f"MUK products: {len(muk_products)}")
    print(f"ASB products: {len(asb_products)}")
