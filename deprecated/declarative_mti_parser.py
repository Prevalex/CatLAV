"""
Example of a data-driven catalog extractor for MTI.

The point is not to fully replace all supplier-specific code, but to move the
shape of the supplier response into data. The code below only knows how to:
1. read a value by a dotted path;
2. check a response status;
3. walk product groups;
4. normalize "one product as dict" and "many products as list".
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class CatalogError(Exception):
    pass


# This is the supplier-specific part.
# If another supplier has the same general structure, we can add another config
# without writing a new parser function.
MTI_CATALOG_SCHEMA = {
    "name": "MTI",
    "error": {
        "status_path": "response.status",
        "ok_value": "1",
        "message_path": "response.error",
    },
    "products": {
        "groups_path": "response.result.productgroup",
        "items_path": "products.product",
        "single_item_is_allowed": True,
    },
}
    

def get_by_path(data: Any, path: str, default: Any = None) -> Any:
    """Read nested dict values by a simple dotted path like 'response.status'."""
    current = data

    for key in path.split("."):
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]

    return current


def ensure_ok_response(data: Any, schema: dict[str, Any]) -> None:
    """Validate the response status using paths from the schema."""
    error_schema = schema["error"]
    status = get_by_path(data, error_schema["status_path"])

    if status != error_schema["ok_value"]:
        message = get_by_path(data, error_schema["message_path"], "Unknown error")
        raise CatalogError(
            f'{schema["name"]} returned an error: {message}. Status: {status}'
        )


def normalize_products(value: Any, single_item_is_allowed: bool) -> list[dict[str, Any]]:
    """
    MTI sometimes returns:
    - product: [{...}, {...}]
    - product: {...}

    For later processing we always want list[dict].
    """
    if isinstance(value, list):
        products = value
    elif isinstance(value, dict) and single_item_is_allowed:
        products = [value]
    else:
        raise CatalogError(f"Expected product list or product dict, got {type(value)}")

    for product in products:
        if not isinstance(product, dict):
            raise CatalogError(f"Expected product dict, got {type(product)}")

    return products


def extract_products(data: Any, schema: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract product dictionaries using only the paths described in schema."""
    ensure_ok_response(data, schema)

    product_schema = schema["products"]
    groups = get_by_path(data, product_schema["groups_path"])

    if not isinstance(groups, list):
        raise CatalogError(f"Expected product groups list, got {type(groups)}")

    catalog: list[dict[str, Any]] = []

    for group in groups:
        raw_products = get_by_path(group, product_schema["items_path"])
        catalog.extend(
            normalize_products(
                raw_products,
                single_item_is_allowed=product_schema["single_item_is_allowed"],
            )
        )

    return catalog


def main() -> None:
    input_path = Path("../mti.cat.in.json")
    output_path = Path("mti_products.declarative.json")

    data = json.loads(input_path.read_text(encoding="utf-8"))
    products = extract_products(data, MTI_CATALOG_SCHEMA)

    output_path.write_text(
        json.dumps(products, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Extracted {len(products)} products to {output_path}")


if __name__ == "__main__":
    main()
