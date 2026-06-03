#!

from enum import StrEnum
from types import NoneType
from typing import Any

from supplier_config.common import FieldSpec, OwnKey, ProductDescriptor, xl_cell_type_gen, xl_cell_type_int, xl_cell_type_float, xl_cell_type_text
from supplier_config.converters import to_str, to_float, to_int, to_bool, to_str_none, to_float_none, to_int_none, to_bool_none
                  
#from .helpers import ...

TAG = "MTI"

class MtiKey(StrEnum):
    esd_return_type = "esd_return_type"
    variants = "variants"
    productgroup_id = "productgroup_id"
    mticode = "mticode"
    idsupplier = "idsupplier"
    model = "model"
    prodname = "prodname"
    prodname_invoice = "prodname_invoice"
    partnum = "partnum"
    partno = "partno"
    brand = "brand"
    reserved = "reserved"
    guarantee = "guarantee"
    price_usd = "price_usd"
    price_uah = "price_uah"
    price_uah_fdp = "price_uah_fdp"
    price_uah_order = "price_uah_order"
    purchase = "purchase"
    rrp = "rrp"
    rrp_control = "rrp_control"
    tnved = "tnved"
    barcode = "barcode"
    country = "country"
    store = "store"
    nds = "nds"
    length = "length"
    width = "width"
    height = "height"
    weight = "weight"
    volume = "volume"

MTI_FIELDS = { 
    MtiKey.esd_return_type: FieldSpec(MtiKey.esd_return_type, Any, None, xl_cell_type_gen, "", False),
    MtiKey.variants: FieldSpec(MtiKey.variants, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    MtiKey.productgroup_id: FieldSpec(MtiKey.productgroup_id, int, to_int, xl_cell_type_int, "", False),
    MtiKey.mticode: FieldSpec(MtiKey.mticode, int, to_int, xl_cell_type_int, "", False),
    MtiKey.idsupplier: FieldSpec(MtiKey.idsupplier, int, to_int, xl_cell_type_int, "", False),
    MtiKey.model: FieldSpec(MtiKey.model, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    MtiKey.prodname: FieldSpec(MtiKey.prodname, str, to_str, xl_cell_type_gen, "", False),
    MtiKey.prodname_invoice: FieldSpec(MtiKey.prodname_invoice, str, to_str, xl_cell_type_gen, "", False),
    MtiKey.partnum: FieldSpec(MtiKey.partnum, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    MtiKey.partno: FieldSpec(MtiKey.partno, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    MtiKey.brand: FieldSpec(MtiKey.brand, str, to_str, xl_cell_type_gen, "", False),
    MtiKey.reserved: FieldSpec(MtiKey.reserved, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.guarantee: FieldSpec(MtiKey.guarantee, int, to_int, xl_cell_type_int, "", False),
    MtiKey.price_usd: FieldSpec(MtiKey.price_usd, Any, None, xl_cell_type_gen, "", False),
    MtiKey.price_uah: FieldSpec(MtiKey.price_uah, float, to_float, xl_cell_type_float, "", False),
    MtiKey.price_uah_fdp: FieldSpec(MtiKey.price_uah_fdp, float, to_float, xl_cell_type_float, "", False),
    MtiKey.price_uah_order: FieldSpec(MtiKey.price_uah_order, float, to_float, xl_cell_type_float, "", False),
    MtiKey.purchase: FieldSpec(MtiKey.purchase, str, to_str, xl_cell_type_gen, "", False),
    MtiKey.rrp: FieldSpec(MtiKey.rrp, float, to_float, xl_cell_type_float, "", False),
    MtiKey.rrp_control: FieldSpec(MtiKey.rrp_control, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.tnved: FieldSpec(MtiKey.tnved, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    MtiKey.barcode: FieldSpec(MtiKey.barcode, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    MtiKey.country: FieldSpec(MtiKey.country, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    MtiKey.store: FieldSpec(MtiKey.store, str, to_str, xl_cell_type_gen, "", False),
    MtiKey.nds: FieldSpec(MtiKey.nds, int, to_int, xl_cell_type_int, "", False),
    MtiKey.length: FieldSpec(MtiKey.length, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.width: FieldSpec(MtiKey.width, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.height: FieldSpec(MtiKey.height, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.weight: FieldSpec(MtiKey.weight, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.volume: FieldSpec(MtiKey.volume, bool, to_bool, xl_cell_type_gen, "", False),
    }

mti_descriptor = ProductDescriptor(MTI_FIELDS)

mti_to_own = {}

erc_config = {
    "name": "MTI",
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
    "source_descriptor": mti_descriptor,
    "to_own": mti_to_own,
}

