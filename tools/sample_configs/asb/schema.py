from __future__ import annotations

from enum import StrEnum
from types import NoneType
from typing import Any

from catlav.converters import (
    to_bool,
    to_bool_none,
    to_float,
    to_float_none,
    to_int,
    to_int_none,
    to_str,
    to_str_none,
)

from catlav.schema import FieldSpec, ProductDescriptor

from application.supplier_config.common import (
    xl_cell_type_float,
    xl_cell_type_gen,
    xl_cell_type_int,
)


SUPPLIER_NAME = "asb"


class SupplierKey(StrEnum):
    WIC = "WIC"
    DESCRIPTION = "DESCRIPTION"
    VENDOR_NAME = "VENDOR_NAME"
    GROUP_NAME = "GROUP_NAME"
    VPF_NAME = "VPF_NAME"
    CURRENCY_CODE = "CURRENCY_CODE"
    AVAIL = "AVAIL"
    RETAIL_PRICE = "RETAIL_PRICE"
    MY_PRICE = "MY_PRICE"
    WARRANTYTERM = "WARRANTYTERM"
    GROUP_ID = "GROUP_ID"
    VENDOR_ID = "VENDOR_ID"
    SMALL_IMAGE = "SMALL_IMAGE"
    PRODUCT_CARD = "PRODUCT_CARD"
    EAN = "EAN"


SUPPLIER_FIELDS = {
    SupplierKey.WIC: FieldSpec(SupplierKey.WIC, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.DESCRIPTION: FieldSpec(SupplierKey.DESCRIPTION, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.VENDOR_NAME: FieldSpec(SupplierKey.VENDOR_NAME, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.GROUP_NAME: FieldSpec(SupplierKey.GROUP_NAME, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.VPF_NAME: FieldSpec(SupplierKey.VPF_NAME, Any, None, xl_cell_type_gen, "", False),
    SupplierKey.CURRENCY_CODE: FieldSpec(SupplierKey.CURRENCY_CODE, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.AVAIL: FieldSpec(SupplierKey.AVAIL, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.RETAIL_PRICE: FieldSpec(SupplierKey.RETAIL_PRICE, (float, NoneType), to_float_none, xl_cell_type_gen, "", False),
    SupplierKey.MY_PRICE: FieldSpec(SupplierKey.MY_PRICE, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.WARRANTYTERM: FieldSpec(SupplierKey.WARRANTYTERM, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    SupplierKey.GROUP_ID: FieldSpec(SupplierKey.GROUP_ID, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.VENDOR_ID: FieldSpec(SupplierKey.VENDOR_ID, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.SMALL_IMAGE: FieldSpec(SupplierKey.SMALL_IMAGE, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.PRODUCT_CARD: FieldSpec(SupplierKey.PRODUCT_CARD, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.EAN: FieldSpec(SupplierKey.EAN, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)
