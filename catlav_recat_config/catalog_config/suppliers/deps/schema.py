from __future__ import annotations

from enum import StrEnum
from types import NoneType
from typing import Any

from catlav import FieldSpec, ProductDescriptor
from catlav.converters import (
    to_bool,
    to_float,
    to_int,
    to_int_none,
    to_str,
)


SUPPLIER_NAME = "deps"


class SupplierKey(StrEnum):
    product_id = 'product_id'
    category_id = 'category_id'
    product_ean = 'product_ean'
    manufacturer_code = 'manufacturer_code'
    product_price = 'product_price'
    retail_price = 'retail_price'
    special_price = 'special_price'
    product_weight = 'product_weight'
    product_manufacturer_id = 'product_manufacturer_id'
    product_quantity = 'product_quantity'
    unlimited = 'unlimited'
    name_ua = 'name_ua'
    name_ru = 'name_ru'
    product_unit = 'product_unit'
    manufacturer = 'manufacturer'
    tax = 'tax'
    hasAttributes = 'hasAttributes'


SUPPLIER_FIELDS = {
    SupplierKey.product_id: FieldSpec(
        SupplierKey.product_id,
        int,  # TODO: inferred type; verify against the data contract.
        to_int,
        "integer",
        "",
        False,
    ),
    SupplierKey.category_id: FieldSpec(
        SupplierKey.category_id,
        int,  # TODO: inferred type; verify against the data contract.
        to_int,
        "integer",
        "",
        False,
    ),
    SupplierKey.product_ean: FieldSpec(
        SupplierKey.product_ean,
        str,  # TODO: inferred type; verify against the data contract.
        to_str,
        "text",
        "",
        False,
    ),
    SupplierKey.manufacturer_code: FieldSpec(
        SupplierKey.manufacturer_code,
        str,  # TODO: inferred type; verify against the data contract.
        to_str,
        "text",
        "",
        False,
    ),
    SupplierKey.product_price: FieldSpec(
        SupplierKey.product_price,
        float,  # TODO: inferred type; verify against the data contract.
        to_float,
        "number",
        "",
        False,
    ),
    SupplierKey.retail_price: FieldSpec(
        SupplierKey.retail_price,
        str,  # TODO: inferred type; verify against the data contract.
        to_str,
        "text",
        "",
        False,
    ),
    SupplierKey.special_price: FieldSpec(
        SupplierKey.special_price,
        int,  # TODO: inferred type; verify against the data contract.
        to_int,
        "integer",
        "",
        False,
    ),
    SupplierKey.product_weight: FieldSpec(
        SupplierKey.product_weight,
        str,  # TODO: inferred type; verify against the data contract.
        to_str,
        "text",
        "",
        False,
    ),
    SupplierKey.product_manufacturer_id: FieldSpec(
        SupplierKey.product_manufacturer_id,
        int,  # TODO: inferred type; verify against the data contract.
        to_int,
        "integer",
        "",
        False,
    ),
    SupplierKey.product_quantity: FieldSpec(
        SupplierKey.product_quantity,
        str,  # TODO: inferred type; verify against the data contract.
        to_str,
        "text",
        "",
        False,
    ),
    SupplierKey.unlimited: FieldSpec(
        SupplierKey.unlimited,
        int,  # TODO: inferred type; verify against the data contract.
        to_int,
        "integer",
        "",
        False,
    ),
    SupplierKey.name_ua: FieldSpec(
        SupplierKey.name_ua,
        str,  # TODO: inferred type; verify against the data contract.
        to_str,
        "text",
        "",
        False,
    ),
    SupplierKey.name_ru: FieldSpec(
        SupplierKey.name_ru,
        str,  # TODO: inferred type; verify against the data contract.
        to_str,
        "text",
        "",
        False,
    ),
    SupplierKey.product_unit: FieldSpec(
        SupplierKey.product_unit,
        int,  # TODO: inferred type; verify against the data contract.
        to_int,
        "integer",
        "",
        False,
    ),
    SupplierKey.manufacturer: FieldSpec(
        SupplierKey.manufacturer,
        Any,  # TODO: inferred type; verify against the data contract.
        None,
        "general",
        "",
        False,
    ),
    SupplierKey.tax: FieldSpec(
        SupplierKey.tax,
        (int, NoneType),  # TODO: inferred type; verify against the data contract.
        to_int_none,
        "integer",
        "",
        True,
    ),
    SupplierKey.hasAttributes: FieldSpec(
        SupplierKey.hasAttributes,
        bool,  # TODO: inferred type; verify against the data contract.
        to_bool,
        "boolean",
        "",
        False,
    ),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)

__all__ = [
    "SUPPLIER_FIELDS",
    "SUPPLIER_NAME",
    "SupplierKey",
    "supplier_descriptor",
]

