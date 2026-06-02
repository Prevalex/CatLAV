from __future__ import annotations

from enum import StrEnum
from typing import Any
from types import NoneType
from alib import (to_str, to_float, to_int, to_bool, to_str_none, to_int_none,
                  xl_cell_type_gen, xl_cell_type_int, xl_cell_type_float)

from helpers import _str, gen_part_uid, is_ean, is_upc

from .common import FieldSpec, OwnKey, ProductDescriptor
from .erc_aux import ERC_NO_MIN_ORDER_CATEGORY_LIST, erc_avail_str, erc_on_stock, erc_warranty_unit, erc_on_the_way, \
    erc_discount, erc_part_url

TAG = "ERC"

class ErcKey(StrEnum):
    vendorId = "vendorId"
    vendor = "vendor"
    categoryId = "categoryId"
    category = "category"
    subCategoryId = "subCategoryId"
    subcategory = "subcategory"
    code = "code"
    gname = "gname"
    sprice = "sprice"
    promoRIC = "promoRIC"
    datefrom = "datefrom"
    dateto = "dateto"
    ddp = "ddp"
    vat = "vat"
    pic = "pic"
    ean = "ean"
    bar = "bar"
    upc = "upc"
    declar = "declar"
    tnvd = "tnvd"
    cert = "cert"
    warr = "warr"
    warrunit = "warrunit"
    addwarrN = "addwarrN"
    addwarrU = "addwarrU"
    addwarrT = "addwarrT"
    width = "width"
    height = "height"
    depth = "depth"
    weight = "weight"
    volume = "volume"
    RRP_UAH = "RRP_UAH"
    monitor = "monitor"
    serialControl = "serialControl"
    isaction = "isaction"
    country = "country"
    whs = "whs"
    stock = "stock"
    reserve = "reserve"
    quantityinbox = "quantityinbox"
    isNewWare = "isNewWare"
    isAllreadyExistWare = "isAllreadyExistWare"
    isNotmakingWare = "isNotmakingWare"
    isTransitU = "isTransitU"
    isTransitW = "isTransitW"
    isTransitY = "isTransitY"
    actions = "actions"
    isMarked = "isMarked"

ERC_FIELDS = {
    ErcKey.vendorId: FieldSpec(ErcKey.vendorId, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.vendor: FieldSpec(ErcKey.vendor, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.categoryId: FieldSpec(ErcKey.categoryId, int, to_int, xl_cell_type_int, "", False),
    ErcKey.category: FieldSpec(ErcKey.category, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.subCategoryId: FieldSpec(ErcKey.subCategoryId, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.subcategory: FieldSpec(ErcKey.subcategory, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.code: FieldSpec(ErcKey.code, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.gname: FieldSpec(ErcKey.gname, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.sprice: FieldSpec(ErcKey.sprice, float, to_float, xl_cell_type_float, "", False),
    ErcKey.promoRIC: FieldSpec(ErcKey.promoRIC, float, to_float, xl_cell_type_float, "", False),
    ErcKey.datefrom: FieldSpec(ErcKey.datefrom, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.dateto: FieldSpec(ErcKey.dateto, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.ddp: FieldSpec(ErcKey.ddp, int, to_int, xl_cell_type_int, "", False),
    ErcKey.vat: FieldSpec(ErcKey.vat, float, to_float, xl_cell_type_float, "", False),
    ErcKey.pic: FieldSpec(ErcKey.pic, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.ean: FieldSpec(ErcKey.ean, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.bar: FieldSpec(ErcKey.bar, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.upc: FieldSpec(ErcKey.upc, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.declar: FieldSpec(ErcKey.declar, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.tnvd: FieldSpec(ErcKey.tnvd, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.cert: FieldSpec(ErcKey.cert, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.warr: FieldSpec(ErcKey.warr, int, to_int, xl_cell_type_int, "", False),
    ErcKey.warrunit: FieldSpec(ErcKey.warrunit, int, to_int, xl_cell_type_int, "", False),
    ErcKey.addwarrN: FieldSpec(ErcKey.addwarrN, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    ErcKey.addwarrU: FieldSpec(ErcKey.addwarrU, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.addwarrT: FieldSpec(ErcKey.addwarrT, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.width: FieldSpec(ErcKey.width, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    ErcKey.height: FieldSpec(ErcKey.height, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    ErcKey.depth: FieldSpec(ErcKey.depth, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    ErcKey.weight: FieldSpec(ErcKey.weight, float, to_float, xl_cell_type_float, "", False),
    ErcKey.volume: FieldSpec(ErcKey.volume, float, to_float, xl_cell_type_float, "", False),
    ErcKey.RRP_UAH: FieldSpec(ErcKey.RRP_UAH, float, to_float, xl_cell_type_float, "", False),
    ErcKey.monitor: FieldSpec(ErcKey.monitor, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.serialControl: FieldSpec(ErcKey.serialControl, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isaction: FieldSpec(ErcKey.isaction, int, to_int, xl_cell_type_int, "", False),
    ErcKey.country: FieldSpec(ErcKey.country, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.whs: FieldSpec(ErcKey.whs, Any, None, xl_cell_type_gen, "", False),
    ErcKey.stock: FieldSpec(ErcKey.stock, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.reserve: FieldSpec(ErcKey.reserve, int, to_int, xl_cell_type_int, "", False),
    ErcKey.quantityinbox: FieldSpec(ErcKey.quantityinbox, int, to_int, xl_cell_type_int, "", False),
    ErcKey.isNewWare: FieldSpec(ErcKey.isNewWare, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isAllreadyExistWare: FieldSpec(ErcKey.isAllreadyExistWare, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isNotmakingWare: FieldSpec(ErcKey.isNotmakingWare, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isTransitU: FieldSpec(ErcKey.isTransitU, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isTransitW: FieldSpec(ErcKey.isTransitW, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isTransitY: FieldSpec(ErcKey.isTransitY, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.actions: FieldSpec(ErcKey.actions, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.isMarked: FieldSpec(ErcKey.isMarked, bool, to_bool, xl_cell_type_gen, "", False),
    }

erc_descriptor = ProductDescriptor(ERC_FIELDS)

erc_to_own = {
    OwnKey.DistName: lambda dic: TAG,
    OwnKey.DistCode: lambda dic: dic[ErcKey.code].strip().upper(),
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[ErcKey.code]),
    OwnKey.EAN: lambda dic: dic[ErcKey.ean] if is_ean(dic[ErcKey.ean]) else "",
    OwnKey.UPC: lambda dic: dic[ErcKey.upc] if is_upc(dic[ErcKey.upc]) else "",
    OwnKey.OnStock: erc_on_stock,
    OwnKey.PartNum: lambda dic: dic[ErcKey.code].strip().upper(),
    OwnKey.PartName: lambda dic: _str(dic[ErcKey.gname]),
    OwnKey.Vendor: lambda dic: dic[ErcKey.vendor].strip(),
    OwnKey.NetPrice: lambda dic: dic[ErcKey.sprice],
    OwnKey.UahPrice: lambda dic: None,
    OwnKey.NetIsUAH: lambda dic: dic[ErcKey.ddp] != 0,
    OwnKey.RrpPrice: lambda dic: dic[ErcKey.RRP_UAH],
    OwnKey.RrpIsUAH: lambda dic: True,
    OwnKey.RrpCtrl: lambda dic: dic[ErcKey.monitor],
    OwnKey.WarrTerm: lambda dic: dic[ErcKey.warr],
    OwnKey.WarrUnit: erc_warranty_unit,
    OwnKey.OnTheWay: erc_on_the_way,
    OwnKey.Discount: erc_discount,
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: lambda dic: (
            dic[ErcKey.subCategoryId] in ERC_NO_MIN_ORDER_CATEGORY_LIST
    ),
    OwnKey.Avail: erc_avail_str,
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: erc_part_url,
    OwnKey.PictUrl: lambda dic: dic[ErcKey.pic],
    OwnKey.GroupID: lambda dic: dic[ErcKey.subCategoryId].split("."),
    OwnKey.GroupNam: lambda dic: dic[ErcKey.subcategory],
    OwnKey.SrcIndex: lambda dic: "",
}


erc_config = {
    "name": "ERC",
    "error": {
        "flag_path": "$.IsError",
        "error_value": True,
        "message_path": "$.ResultMessages",
        "code_path": "$.ErrorCode",
    },
    "cat": {
        "kind": "items",
        "path": "$[*]",
    },
    "grp": {
        "kind": "groups",
        "path": "$.Data[*]",
        "transform": {
            "kind": "split_field",
            "id_field": "ID",
            "separator": ".",
            "name_field": "Name",
            "strip_name": True,
        },
        # Temporary data correction. Later this should come from an external CSV.
        "extra_rows": [
            ["102", "13", "01", "03", "Офісні програми для дому / малого офісу"],
        ],
        "sort_by_code": True,
    },
    "source_descriptor": erc_descriptor,
    "to_own": erc_to_own,
}
