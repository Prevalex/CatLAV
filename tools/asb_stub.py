#!

from enum import StrEnum
from types import NoneType
from typing import Any

from supplier_config.common import FieldSpec, OwnKey, ProductDescriptor, xl_cell_type_gen, xl_cell_type_int, xl_cell_type_float, xl_cell_type_text
from supplier_config.converters import to_str, to_float, to_int, to_bool, to_str_none, to_float_none, to_int_none, to_bool_none
                  
#from .asb_aux import ...

TAG = "ASB"

class AsbKey(StrEnum):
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

ASB_FIELDS = { 
    AsbKey.WIC: FieldSpec(AsbKey.WIC, str, to_str, xl_cell_type_gen, "", False),
    AsbKey.DESCRIPTION: FieldSpec(AsbKey.DESCRIPTION, str, to_str, xl_cell_type_gen, "", False),
    AsbKey.VENDOR_NAME: FieldSpec(AsbKey.VENDOR_NAME, str, to_str, xl_cell_type_gen, "", False),
    AsbKey.GROUP_NAME: FieldSpec(AsbKey.GROUP_NAME, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    AsbKey.VPF_NAME: FieldSpec(AsbKey.VPF_NAME, Any, None, xl_cell_type_gen, "", False),
    AsbKey.CURRENCY_CODE: FieldSpec(AsbKey.CURRENCY_CODE, str, to_str, xl_cell_type_gen, "", False),
    AsbKey.AVAIL: FieldSpec(AsbKey.AVAIL, str, to_str, xl_cell_type_gen, "", False),
    AsbKey.RETAIL_PRICE: FieldSpec(AsbKey.RETAIL_PRICE, (float, NoneType), to_float_none, xl_cell_type_gen, "", False),
    AsbKey.MY_PRICE: FieldSpec(AsbKey.MY_PRICE, float, to_float, xl_cell_type_float, "", False),
    AsbKey.WARRANTYTERM: FieldSpec(AsbKey.WARRANTYTERM, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    AsbKey.GROUP_ID: FieldSpec(AsbKey.GROUP_ID, int, to_int, xl_cell_type_int, "", False),
    AsbKey.VENDOR_ID: FieldSpec(AsbKey.VENDOR_ID, int, to_int, xl_cell_type_int, "", False),
    AsbKey.SMALL_IMAGE: FieldSpec(AsbKey.SMALL_IMAGE, str, to_str, xl_cell_type_gen, "", False),
    AsbKey.PRODUCT_CARD: FieldSpec(AsbKey.PRODUCT_CARD, str, to_str, xl_cell_type_gen, "", False),
    AsbKey.EAN: FieldSpec(AsbKey.EAN, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    }

asb_descriptor = ProductDescriptor(ASB_FIELDS)

asb_to_own = {}

erc_config = {
    "name": "ASB",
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
    "source_descriptor": asb_descriptor,
    "to_own": asb_to_own,
}

