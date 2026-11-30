from __future__ import annotations

from enum import StrEnum
from types import NoneType
from typing import Any

from catlav.converters import (
    to_bool,
    to_float,
    to_int,
    to_int_none,
    to_str,
    to_str_none,
)

from catlav.schema import FieldSpec, ProductDescriptor

from ...schema import (
    xl_cell_type_float,
    xl_cell_type_gen,
    xl_cell_type_int,
)


SUPPLIER_NAME = "mti"


class SupplierKey(StrEnum):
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


SUPPLIER_FIELDS: dict[StrEnum, FieldSpec] = {
    SupplierKey.esd_return_type: FieldSpec(
        SupplierKey.esd_return_type, Any, None, xl_cell_type_gen, "", False
    ),
    SupplierKey.variants: FieldSpec(
        SupplierKey.variants, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    SupplierKey.productgroup_id: FieldSpec(
        SupplierKey.productgroup_id, int, to_int, xl_cell_type_int, "", False
    ),
    SupplierKey.mticode: FieldSpec(SupplierKey.mticode, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.idsupplier: FieldSpec(
        SupplierKey.idsupplier, int, to_int, xl_cell_type_int, "", False
    ),
    SupplierKey.model: FieldSpec(
        SupplierKey.model, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    SupplierKey.prodname: FieldSpec(
        SupplierKey.prodname, str, to_str, xl_cell_type_gen, "", False
    ),
    SupplierKey.prodname_invoice: FieldSpec(
        SupplierKey.prodname_invoice, str, to_str, xl_cell_type_gen, "", False
    ),
    SupplierKey.partnum: FieldSpec(
        SupplierKey.partnum, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    SupplierKey.partno: FieldSpec(
        SupplierKey.partno, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    SupplierKey.brand: FieldSpec(SupplierKey.brand, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.reserved: FieldSpec(
        SupplierKey.reserved, int, to_int, xl_cell_type_int, "", False
    ),
    SupplierKey.guarantee: FieldSpec(
        SupplierKey.guarantee, int, to_int, xl_cell_type_int, "", False
    ),
    SupplierKey.price_usd: FieldSpec(
        SupplierKey.price_usd, Any, None, xl_cell_type_gen, "", False
    ),
    SupplierKey.price_uah: FieldSpec(
        SupplierKey.price_uah, float, to_float, xl_cell_type_float, "", False
    ),
    SupplierKey.price_uah_fdp: FieldSpec(
        SupplierKey.price_uah_fdp, float, to_float, xl_cell_type_float, "", False
    ),
    SupplierKey.price_uah_order: FieldSpec(
        SupplierKey.price_uah_order, float, to_float, xl_cell_type_float, "", False
    ),
    SupplierKey.purchase: FieldSpec(
        SupplierKey.purchase, str, to_str, xl_cell_type_gen, "", False
    ),
    SupplierKey.rrp: FieldSpec(SupplierKey.rrp, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.rrp_control: FieldSpec(
        SupplierKey.rrp_control, bool, to_bool, xl_cell_type_gen, "", False
    ),
    SupplierKey.tnved: FieldSpec(
        SupplierKey.tnved, (int, NoneType), to_int_none, xl_cell_type_gen, "", False
    ),
    SupplierKey.barcode: FieldSpec(
        SupplierKey.barcode, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    SupplierKey.country: FieldSpec(
        SupplierKey.country, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    SupplierKey.store: FieldSpec(SupplierKey.store, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.nds: FieldSpec(SupplierKey.nds, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.length: FieldSpec(SupplierKey.length, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.width: FieldSpec(SupplierKey.width, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.height: FieldSpec(SupplierKey.height, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.weight: FieldSpec(SupplierKey.weight, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.volume: FieldSpec(SupplierKey.volume, bool, to_bool, xl_cell_type_gen, "", False),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)

