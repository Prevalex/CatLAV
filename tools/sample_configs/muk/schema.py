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


SUPPLIER_NAME = "muk"


class SupplierKey(StrEnum):
    NAME = "NAME"
    FULL_NAME = "FULL_NAME"
    PART_NUMBER = "PART_NUMBER"
    MODEL = "MODEL"
    GUID = "GUID"
    VENDOR = "VENDOR"
    VENDOR_GUID = "VENDOR_GUID"
    KOD1 = "KOD1"
    KOD2 = "KOD2"
    KOD3 = "KOD3"
    KOD1_GUID = "KOD1_GUID"
    KOD2_GUID = "KOD2_GUID"
    KOD3_GUID = "KOD3_GUID"
    DESCRIPTION = "DESCRIPTION"
    NAME_PREFIX = "NAME_PREFIX"
    FULL_NAME_BUH = "FULL_NAME_BUH"
    TNVED = "TNVED"
    WARRANTY = "WARRANTY"
    EXPECTED = "EXPECTED"
    EXPECTED_DATE = "EXPECTED_DATE"
    TRANSIT = "TRANSIT"
    PRICE_CHANGE = "PRICE_CHANGE"
    ACTION = "ACTION"
    DEFECTS = "DEFECTS"
    PRICE_UAH = "PRICE_UAH"
    AVAILABLITYRRC = "AVAILABLITYRRC"
    PRICE_RETAIL = "PRICE_RETAIL"
    PRICE_DILER = "PRICE_DILER"
    TRANSLATION = "TRANSLATION"
    TYPE_ITEM = "TYPE_ITEM"
    COMMENT = "COMMENT"
    STATUS = "STATUS"
    TYPE_PRICE = "TYPE_PRICE"
    AVAILABLE = "AVAILABLE"
    QUANTITY = "QUANTITY"
    QUANTITY_M = "QUANTITY_M"
    QUANTITY_K = "QUANTITY_K"
    IMAG = "IMAG"
    EAN = "EAN"


SUPPLIER_FIELDS = {
    SupplierKey.NAME: FieldSpec(SupplierKey.NAME, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.FULL_NAME: FieldSpec(SupplierKey.FULL_NAME, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.PART_NUMBER: FieldSpec(SupplierKey.PART_NUMBER, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.MODEL: FieldSpec(SupplierKey.MODEL, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.GUID: FieldSpec(SupplierKey.GUID, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.VENDOR: FieldSpec(SupplierKey.VENDOR, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.VENDOR_GUID: FieldSpec(SupplierKey.VENDOR_GUID, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.KOD1: FieldSpec(SupplierKey.KOD1, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.KOD2: FieldSpec(SupplierKey.KOD2, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.KOD3: FieldSpec(SupplierKey.KOD3, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.KOD1_GUID: FieldSpec(SupplierKey.KOD1_GUID, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.KOD2_GUID: FieldSpec(SupplierKey.KOD2_GUID, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.KOD3_GUID: FieldSpec(SupplierKey.KOD3_GUID, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.DESCRIPTION: FieldSpec(SupplierKey.DESCRIPTION, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.NAME_PREFIX: FieldSpec(SupplierKey.NAME_PREFIX, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.FULL_NAME_BUH: FieldSpec(SupplierKey.FULL_NAME_BUH, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.TNVED: FieldSpec(SupplierKey.TNVED, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.WARRANTY: FieldSpec(SupplierKey.WARRANTY, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    SupplierKey.EXPECTED: FieldSpec(SupplierKey.EXPECTED, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.EXPECTED_DATE: FieldSpec(SupplierKey.EXPECTED_DATE, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.TRANSIT: FieldSpec(SupplierKey.TRANSIT, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.PRICE_CHANGE: FieldSpec(SupplierKey.PRICE_CHANGE, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.ACTION: FieldSpec(SupplierKey.ACTION, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.DEFECTS: FieldSpec(SupplierKey.DEFECTS, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.PRICE_UAH: FieldSpec(SupplierKey.PRICE_UAH, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.AVAILABLITYRRC: FieldSpec(SupplierKey.AVAILABLITYRRC, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.PRICE_RETAIL: FieldSpec(SupplierKey.PRICE_RETAIL, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.PRICE_DILER: FieldSpec(SupplierKey.PRICE_DILER, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.TRANSLATION: FieldSpec(SupplierKey.TRANSLATION, Any, None, xl_cell_type_gen, "", False),
    SupplierKey.TYPE_ITEM: FieldSpec(SupplierKey.TYPE_ITEM, Any, None, xl_cell_type_gen, "", False),
    SupplierKey.COMMENT: FieldSpec(SupplierKey.COMMENT, Any, None, xl_cell_type_gen, "", False),
    SupplierKey.STATUS: FieldSpec(SupplierKey.STATUS, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.TYPE_PRICE: FieldSpec(SupplierKey.TYPE_PRICE, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.AVAILABLE: FieldSpec(SupplierKey.AVAILABLE, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.QUANTITY: FieldSpec(SupplierKey.QUANTITY, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.QUANTITY_M: FieldSpec(SupplierKey.QUANTITY_M, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.QUANTITY_K: FieldSpec(SupplierKey.QUANTITY_K, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.IMAG: FieldSpec(SupplierKey.IMAG, Any, None, xl_cell_type_gen, "", False),
    SupplierKey.EAN: FieldSpec(SupplierKey.EAN, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)
