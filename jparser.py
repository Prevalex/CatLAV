"""
Catalog parsers based on python-jsonpath.

The supplier-specific knowledge is stored in schemas:
- how to detect an error response;
- where product dictionaries are located.

The public functions intentionally mirror parser.py:
- parse_erc_response(json_response)
- parse_mti_response(json_response)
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
    data = json.loads(json_response)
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


if __name__ == "__main__":
    erc_products = parse_erc_response(Path("erc.cat.in.json").read_text(encoding="utf-8"))
    mti_products = parse_mti_response(Path("mti.cat.in.json").read_text(encoding="utf-8"))

    Path("ERC_PARSED_CAT.json").write_text(
        json.dumps(erc_products, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    Path("MTI_PARSED_CAT.json").write_text(
        json.dumps(mti_products, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"ERC products: {len(erc_products)}")
    print(f"MTI products: {len(mti_products)}")
