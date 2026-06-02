from __future__ import annotations

from enum import StrEnum
from types import NoneType
from typing import Any
from helpers import gen_part_uid, is_ean, is_upc, _str
from supplier_config.common import FieldSpec, OwnKey, ProductDescriptor
from alib import (
    to_str,
    to_float,
    to_int,
    to_bool,
    to_str_none,
    to_float_none,
    to_int_none,
    to_bool_none,
    xl_cell_type_gen,
    xl_cell_type_int,
    xl_cell_type_float,
    xl_cell_type_text,
)

from .mti_aux import _mti_n, MTI_NO_MIN_ORDER_CATEGORY_LIST, MTI_NOTEBOOK_CAT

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
    MtiKey.esd_return_type: FieldSpec(
        MtiKey.esd_return_type, Any, None, xl_cell_type_gen, "", False
    ),
    MtiKey.variants: FieldSpec(
        MtiKey.variants, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    MtiKey.productgroup_id: FieldSpec(
        MtiKey.productgroup_id, int, to_int, xl_cell_type_int, "", False
    ),
    MtiKey.mticode: FieldSpec(MtiKey.mticode, int, to_int, xl_cell_type_int, "", False),
    MtiKey.idsupplier: FieldSpec(
        MtiKey.idsupplier, int, to_int, xl_cell_type_int, "", False
    ),
    MtiKey.model: FieldSpec(
        MtiKey.model, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    MtiKey.prodname: FieldSpec(
        MtiKey.prodname, str, to_str, xl_cell_type_gen, "", False
    ),
    MtiKey.prodname_invoice: FieldSpec(
        MtiKey.prodname_invoice, str, to_str, xl_cell_type_gen, "", False
    ),
    MtiKey.partnum: FieldSpec(
        MtiKey.partnum, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    MtiKey.partno: FieldSpec(
        MtiKey.partno, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    MtiKey.brand: FieldSpec(MtiKey.brand, str, to_str, xl_cell_type_gen, "", False),
    MtiKey.reserved: FieldSpec(
        MtiKey.reserved, bool, to_bool, xl_cell_type_gen, "", False
    ),
    MtiKey.guarantee: FieldSpec(
        MtiKey.guarantee, int, to_int, xl_cell_type_int, "", False
    ),
    MtiKey.price_usd: FieldSpec(
        MtiKey.price_usd, Any, None, xl_cell_type_gen, "", False
    ),
    MtiKey.price_uah: FieldSpec(
        MtiKey.price_uah, float, to_float, xl_cell_type_float, "", False
    ),
    MtiKey.price_uah_fdp: FieldSpec(
        MtiKey.price_uah_fdp, float, to_float, xl_cell_type_float, "", False
    ),
    MtiKey.price_uah_order: FieldSpec(
        MtiKey.price_uah_order, float, to_float, xl_cell_type_float, "", False
    ),
    MtiKey.purchase: FieldSpec(
        MtiKey.purchase, str, to_str, xl_cell_type_gen, "", False
    ),
    MtiKey.rrp: FieldSpec(MtiKey.rrp, float, to_float, xl_cell_type_float, "", False),
    MtiKey.rrp_control: FieldSpec(
        MtiKey.rrp_control, bool, to_bool, xl_cell_type_gen, "", False
    ),
    MtiKey.tnved: FieldSpec(
        MtiKey.tnved, (int, NoneType), to_int_none, xl_cell_type_gen, "", False
    ),
    MtiKey.barcode: FieldSpec(
        MtiKey.barcode, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    MtiKey.country: FieldSpec(
        MtiKey.country, (str, NoneType), to_str_none, xl_cell_type_gen, "", False
    ),
    MtiKey.store: FieldSpec(MtiKey.store, str, to_str, xl_cell_type_gen, "", False),
    MtiKey.nds: FieldSpec(MtiKey.nds, int, to_int, xl_cell_type_int, "", False),
    MtiKey.length: FieldSpec(MtiKey.length, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.width: FieldSpec(MtiKey.width, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.height: FieldSpec(MtiKey.height, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.weight: FieldSpec(MtiKey.weight, bool, to_bool, xl_cell_type_gen, "", False),
    MtiKey.volume: FieldSpec(MtiKey.volume, bool, to_bool, xl_cell_type_gen, "", False),
}

mti_descriptor = ProductDescriptor(MTI_FIELDS)

mti_to_own = {
    OwnKey.DistName: lambda dic: TAG,
    OwnKey.DistCode: lambda dic: dic[MtiKey.mticode].strip(),
    OwnKey.ShortUID: lambda dic: gen_part_uid(
        dic[MtiKey.mticode], dic[MtiKey.variants]
    ),
    OwnKey.EAN: lambda dic: dic[MtiKey.barcode] if is_ean(dic[MtiKey.barcode]) else "",
    OwnKey.UPC: lambda dic: dic[MtiKey.barcode] if is_upc(dic[MtiKey.barcode]) else "",
    OwnKey.OnStock: lambda dic: True if (dic[MtiKey.store] != "0") else False,
    OwnKey.PartNum: lambda dic: (
        dic[MtiKey.partnum].strip().upper()
        if dic[MtiKey.partnum]
        else dic[MtiKey.model].strip().upper()
        if dic[MtiKey.model]
        else dic[MtiKey.prodname_invoice]
    ),
    OwnKey.PartName: lambda dic: (
        _mti_n(_str(dic[MtiKey.prodname]))
        if dic[MtiKey.productgroup_id] == MTI_NOTEBOOK_CAT
        else _str(dic[MtiKey.prodname])
    ),
    OwnKey.Vendor: lambda dic: dic[MtiKey.brand].strip(),  # .split(maxsplit=1)[0],
    OwnKey.NetPrice: lambda dic: float(dic[MtiKey.price_uah_order]),
    OwnKey.UahPrice: lambda dic: None,  # заполняется позже
    OwnKey.NetIsUAH: lambda dic: True,
    OwnKey.RrpPrice: lambda dic: float(dic[MtiKey.rrp]),
    OwnKey.RrpIsUAH: lambda dic: True,
    OwnKey.RrpCtrl: lambda dic: to_bool(dic[MtiKey.rrp_control]),
    OwnKey.WarrTerm: lambda dic: dic[MtiKey.guarantee],
    OwnKey.WarrUnit: lambda dic: "M",
    OwnKey.OnTheWay: lambda dic: False,
    OwnKey.Discount: lambda dic: True if MtiKey.variants else False,
    OwnKey.DistRate: lambda dic: 00.0000,
    OwnKey.NoMinOrd: lambda dic: (
        True
        if (dic[MtiKey.productgroup_id] in MTI_NO_MIN_ORDER_CATEGORY_LIST)
        else False
    ),
    # OwnKey.stock_id: lambda dic: 0,
    OwnKey.Avail: lambda dic: (
        dic[MtiKey.store]
        + (("; R:" + dic[MtiKey.reserved]) if dic[MtiKey.reserved] != "0" else "")
    ),
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: lambda dic: "https://url",
    OwnKey.PictUrl: lambda dic: "https://url",
    OwnKey.GroupID: lambda dic: (
        [dic[MtiKey.productgroup_id]] if dic[MtiKey.productgroup_id] else []
    ),
    OwnKey.GroupNam: lambda dic: "N/A",  # Будет заполнен при применении extended info
    OwnKey.SrcIndex: lambda dic: "",
}

mti_config = {
    "name": "MTI",
    "error": {
        "status_path": "$.response.status",
        "ok_value": "1",
        "message_path": "$.response.error",
    },
    "cat": {
        "kind": "items",
        "path": "$.response.result.productgroup[*].products.product",
    },
    "grp": {
        "kind": "groups",
        "path": "$.root.categorieslist.category[*]",
        "transform": {
            "kind": "fields",
            "fields": ["@parentID", "@id", "#text"],
        },
    },
    "source_descriptor": mti_descriptor,
    "to_own": mti_to_own,
}
