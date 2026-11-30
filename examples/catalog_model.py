"""Small application-owned schema and mapping shared by offline examples."""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Mapping

from catlav import FieldSpec, ProductDescriptor, RequestRule
from catlav.converters import to_float, to_int, to_str


class ResponseKind(StrEnum):
    """Response vocabulary owned by this example application."""

    catalog = "catalog"


class SourceKey(StrEnum):
    sku = "sku"
    product_name = "title"
    price = "price"
    stock = "stock"


class OwnKey(StrEnum):
    part_number = "part_number"
    name = "name"
    price = "price"
    stock = "stock"


SOURCE_DESCRIPTOR = ProductDescriptor(
    {
        SourceKey.sku: FieldSpec(SourceKey.sku, str, to_str, "text"),
        SourceKey.product_name: FieldSpec(
            SourceKey.product_name,
            str,
            to_str,
            "text",
        ),
        SourceKey.price: FieldSpec(SourceKey.price, float, to_float, "number"),
        SourceKey.stock: FieldSpec(SourceKey.stock, int, to_int, "number"),
    }
)

SOURCE_TO_OWN = {
    OwnKey.part_number: lambda record, context: record[SourceKey.sku],
    OwnKey.name: lambda record, context: record[SourceKey.product_name],
    OwnKey.price: lambda record, context: record[SourceKey.price],
    OwnKey.stock: lambda record, context: record[SourceKey.stock],
}

SAMPLE_RESPONSE = {
    "products": [
        {
            "sku": "A-1",
            "title": "Keyboard",
            "price": "49.50",
            "stock": "3",
        },
        {
            "sku": "B-2",
            "title": "Mouse",
            "price": "19.25",
            "stock": "7",
        },
    ],
}

EXPECTED_PRODUCTS = [
    {
        "part_number": "A-1",
        "name": "Keyboard",
        "price": 49.5,
        "stock": 3,
    },
    {
        "part_number": "B-2",
        "name": "Mouse",
        "price": 19.25,
        "stock": 7,
    },
]


def make_supplier_config(
    requests: Mapping[str, RequestRule],
) -> dict[str, Any]:
    """Build a minimal application-owned config around the supplied requests."""
    return {
        "name": "example",
        "parsers": {
            ResponseKind.catalog: {
                "kind": "items",
                "path": "$.products[*]",
            },
        },
        "mappings": {
            ResponseKind.catalog: {
                "source_descriptor": SOURCE_DESCRIPTOR,
                "mapping": SOURCE_TO_OWN,
            },
        },
        "requests": dict(requests),
    }
