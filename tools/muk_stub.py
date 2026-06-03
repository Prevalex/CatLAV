#!

from enum import StrEnum
from types import NoneType
from typing import Any

from supplier_config.common import FieldSpec, OwnKey, ProductDescriptor, xl_cell_type_gen, xl_cell_type_int, xl_cell_type_float, xl_cell_type_text
from supplier_config.converters import to_str, to_float, to_int, to_bool, to_str_none, to_float_none, to_int_none, to_bool_none
                  
#from .muk_aux import ...

TAG = "MUK"

class MukKey(StrEnum):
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

MUK_FIELDS = { 
    MukKey.NAME: FieldSpec(MukKey.NAME, str, to_str, xl_cell_type_gen, "", False),
    MukKey.FULL_NAME: FieldSpec(MukKey.FULL_NAME, str, to_str, xl_cell_type_gen, "", False),
    MukKey.PART_NUMBER: FieldSpec(MukKey.PART_NUMBER, str, to_str, xl_cell_type_gen, "", False),
    MukKey.MODEL: FieldSpec(MukKey.MODEL, str, to_str, xl_cell_type_gen, "", False),
    MukKey.GUID: FieldSpec(MukKey.GUID, str, to_str, xl_cell_type_gen, "", False),
    MukKey.VENDOR: FieldSpec(MukKey.VENDOR, str, to_str, xl_cell_type_gen, "", False),
    MukKey.VENDOR_GUID: FieldSpec(MukKey.VENDOR_GUID, str, to_str, xl_cell_type_gen, "", False),
    MukKey.KOD1: FieldSpec(MukKey.KOD1, str, to_str, xl_cell_type_gen, "", False),
    MukKey.KOD2: FieldSpec(MukKey.KOD2, str, to_str, xl_cell_type_gen, "", False),
    MukKey.KOD3: FieldSpec(MukKey.KOD3, str, to_str, xl_cell_type_gen, "", False),
    MukKey.KOD1_GUID: FieldSpec(MukKey.KOD1_GUID, str, to_str, xl_cell_type_gen, "", False),
    MukKey.KOD2_GUID: FieldSpec(MukKey.KOD2_GUID, str, to_str, xl_cell_type_gen, "", False),
    MukKey.KOD3_GUID: FieldSpec(MukKey.KOD3_GUID, str, to_str, xl_cell_type_gen, "", False),
    MukKey.DESCRIPTION: FieldSpec(MukKey.DESCRIPTION, str, to_str, xl_cell_type_gen, "", False),
    MukKey.NAME_PREFIX: FieldSpec(MukKey.NAME_PREFIX, str, to_str, xl_cell_type_gen, "", False),
    MukKey.FULL_NAME_BUH: FieldSpec(MukKey.FULL_NAME_BUH, str, to_str, xl_cell_type_gen, "", False),
    MukKey.TNVED: FieldSpec(MukKey.TNVED, str, to_str, xl_cell_type_gen, "", False),
    MukKey.WARRANTY: FieldSpec(MukKey.WARRANTY, str, to_str, xl_cell_type_gen, "", False),
    MukKey.EXPECTED: FieldSpec(MukKey.EXPECTED, bool, to_bool, xl_cell_type_gen, "", False),
    MukKey.EXPECTED_DATE: FieldSpec(MukKey.EXPECTED_DATE, str, to_str, xl_cell_type_gen, "", False),
    MukKey.TRANSIT: FieldSpec(MukKey.TRANSIT, bool, to_bool, xl_cell_type_gen, "", False),
    MukKey.PRICE_CHANGE: FieldSpec(MukKey.PRICE_CHANGE, bool, to_bool, xl_cell_type_gen, "", False),
    MukKey.ACTION: FieldSpec(MukKey.ACTION, bool, to_bool, xl_cell_type_gen, "", False),
    MukKey.DEFECTS: FieldSpec(MukKey.DEFECTS, bool, to_bool, xl_cell_type_gen, "", False),
    MukKey.PRICE_UAH: FieldSpec(MukKey.PRICE_UAH, float, to_float, xl_cell_type_float, "", False),
    MukKey.AVAILABLITYRRC: FieldSpec(MukKey.AVAILABLITYRRC, int, to_int, xl_cell_type_int, "", False),
    MukKey.PRICE_RETAIL: FieldSpec(MukKey.PRICE_RETAIL, float, to_float, xl_cell_type_float, "", False),
    MukKey.PRICE_DILER: FieldSpec(MukKey.PRICE_DILER, float, to_float, xl_cell_type_float, "", False),
    MukKey.TRANSLATION: FieldSpec(MukKey.TRANSLATION, Any, None, xl_cell_type_gen, "", False),
    MukKey.TYPE_ITEM: FieldSpec(MukKey.TYPE_ITEM, Any, None, xl_cell_type_gen, "", False),
    MukKey.COMMENT: FieldSpec(MukKey.COMMENT, Any, None, xl_cell_type_gen, "", False),
    MukKey.STATUS: FieldSpec(MukKey.STATUS, str, to_str, xl_cell_type_gen, "", False),
    MukKey.TYPE_PRICE: FieldSpec(MukKey.TYPE_PRICE, str, to_str, xl_cell_type_gen, "", False),
    MukKey.AVAILABLE: FieldSpec(MukKey.AVAILABLE, bool, to_bool, xl_cell_type_gen, "", False),
    MukKey.QUANTITY: FieldSpec(MukKey.QUANTITY, str, to_str, xl_cell_type_gen, "", False),
    MukKey.QUANTITY_M: FieldSpec(MukKey.QUANTITY_M, int, to_int, xl_cell_type_int, "", False),
    MukKey.QUANTITY_K: FieldSpec(MukKey.QUANTITY_K, int, to_int, xl_cell_type_int, "", False),
    MukKey.IMAG: FieldSpec(MukKey.IMAG, Any, None, xl_cell_type_gen, "", False),
    MukKey.EAN: FieldSpec(MukKey.EAN, str, to_str, xl_cell_type_gen, "", False),
    }

muk_descriptor = ProductDescriptor(MUK_FIELDS)

muk_to_own = {}

erc_config = {
    "name": "MUK",
    "error": {},
    "cat": {
        "kind": "",
        "path": "",
    },
    "grp": {
        "kind": "",
        "path": "",
        "transform": {},
    },
    "source_descriptor": muk_descriptor,
    "to_own": muk_to_own,
}

