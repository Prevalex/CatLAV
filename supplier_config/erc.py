from __future__ import annotations

from enum import StrEnum
from typing import Any

from alib import match_dict_by_key_value, safe_url
from helpers import _str, gen_part_uid, is_ean, is_upc

from .common import (
    FieldSpec,
    OwnKey,
    ProductDescriptor,
    to_bool,
    to_float,
    to_int,
    to_str,
    xl_cell_type_float,
    xl_cell_type_gen,
    xl_cell_type_int,
    xl_cell_type_text,
)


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
    ErcKey.vendorId: FieldSpec(ErcKey.vendorId, str, to_str, xl_cell_type_text, "", False),
    ErcKey.vendor: FieldSpec(ErcKey.vendor, str, to_str, xl_cell_type_text, "", False),
    ErcKey.categoryId: FieldSpec(ErcKey.categoryId, str, to_str, xl_cell_type_text, "", False),
    ErcKey.category: FieldSpec(ErcKey.category, str, to_str, xl_cell_type_text, "", False),
    ErcKey.subCategoryId: FieldSpec(ErcKey.subCategoryId, str, to_str, xl_cell_type_text, "", False),
    ErcKey.subcategory: FieldSpec(ErcKey.subcategory, str, to_str, xl_cell_type_text, "", False),
    ErcKey.code: FieldSpec(ErcKey.code, str, to_str, xl_cell_type_text, "", False),
    ErcKey.gname: FieldSpec(ErcKey.gname, str, to_str, xl_cell_type_text, "", False),
    ErcKey.sprice: FieldSpec(ErcKey.sprice, float, to_float, xl_cell_type_float, "", False),
    ErcKey.promoRIC: FieldSpec(ErcKey.promoRIC, float, to_float, xl_cell_type_float, "", False),
    ErcKey.datefrom: FieldSpec(ErcKey.datefrom, Any, to_str, xl_cell_type_gen, "", False),
    ErcKey.dateto: FieldSpec(ErcKey.dateto, Any, to_str, xl_cell_type_gen, "", False),
    ErcKey.ddp: FieldSpec(ErcKey.ddp, int, to_int, xl_cell_type_int, "", False),
    ErcKey.vat: FieldSpec(ErcKey.vat, float, to_float, xl_cell_type_float, "", False),
    ErcKey.pic: FieldSpec(ErcKey.pic, str, to_str, xl_cell_type_text, "", False),
    ErcKey.ean: FieldSpec(ErcKey.ean, str, to_str, xl_cell_type_text, "", False),
    ErcKey.bar: FieldSpec(ErcKey.bar, str, to_str, xl_cell_type_text, "", False),
    ErcKey.upc: FieldSpec(ErcKey.upc, str, to_str, xl_cell_type_text, "", False),
    ErcKey.declar: FieldSpec(ErcKey.declar, Any, None, xl_cell_type_gen, "", False),
    ErcKey.tnvd: FieldSpec(ErcKey.tnvd, str, to_str, xl_cell_type_text, "", False),
    ErcKey.cert: FieldSpec(ErcKey.cert, Any, None, xl_cell_type_gen, "", False),
    ErcKey.warr: FieldSpec(ErcKey.warr, int, to_int, xl_cell_type_int, "", False),
    ErcKey.warrunit: FieldSpec(ErcKey.warrunit, str, to_str, xl_cell_type_text, "", False),
    ErcKey.addwarrN: FieldSpec(ErcKey.addwarrN, Any, None, xl_cell_type_gen, "", False),
    ErcKey.addwarrU: FieldSpec(ErcKey.addwarrU, str, to_str, xl_cell_type_text, "", False),
    ErcKey.addwarrT: FieldSpec(ErcKey.addwarrT, str, to_str, xl_cell_type_text, "", False),
    ErcKey.width: FieldSpec(ErcKey.width, int, to_int, xl_cell_type_int, "", False),
    ErcKey.height: FieldSpec(ErcKey.height, int, to_int, xl_cell_type_int, "", False),
    ErcKey.depth: FieldSpec(ErcKey.depth, int, to_int, xl_cell_type_int, "", False),
    ErcKey.weight: FieldSpec(ErcKey.weight, float, to_float, xl_cell_type_float, "", False),
    ErcKey.volume: FieldSpec(ErcKey.volume, float, to_float, xl_cell_type_float, "", False),
    ErcKey.RRP_UAH: FieldSpec(ErcKey.RRP_UAH, float, to_float, xl_cell_type_float, "", False),
    ErcKey.monitor: FieldSpec(ErcKey.monitor, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.serialControl: FieldSpec(ErcKey.serialControl, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isaction: FieldSpec(ErcKey.isaction, int, to_int, xl_cell_type_int, "", False),
    ErcKey.country: FieldSpec(ErcKey.country, str, to_str, xl_cell_type_text, "", False),
    ErcKey.whs: FieldSpec(ErcKey.whs, list, None, xl_cell_type_text, "", False),
    ErcKey.stock: FieldSpec(ErcKey.stock, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.reserve: FieldSpec(ErcKey.reserve, int, to_int, xl_cell_type_int, "", False),
    ErcKey.quantityinbox: FieldSpec(ErcKey.quantityinbox, int, to_int, xl_cell_type_int, "", False),
    ErcKey.isNewWare: FieldSpec(ErcKey.isNewWare, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isAllreadyExistWare: FieldSpec(ErcKey.isAllreadyExistWare, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isNotmakingWare: FieldSpec(ErcKey.isNotmakingWare, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isTransitU: FieldSpec(ErcKey.isTransitU, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isTransitW: FieldSpec(ErcKey.isTransitW, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.isTransitY: FieldSpec(ErcKey.isTransitY, bool, to_bool, xl_cell_type_gen, "", False),
    ErcKey.actions: FieldSpec(ErcKey.actions, str, to_str, xl_cell_type_text, "", False),
    ErcKey.isMarked: FieldSpec(ErcKey.isMarked, bool, to_bool, xl_cell_type_gen, "", False),
}


erc_descriptor = ProductDescriptor(ERC_FIELDS)

ERC_NO_MIN_ORDER_CATEGORY_LIST = ["103.05.05.01", "103.05.05.02", "103.05.04.03"]
ERC_INT_DESC_URL_PATTERN = r"https://connect.erc.ua/dsk.aspx?w={}"
ERC_DIST_MARK = "ERC"


def erc_whs5(dic: dict[str, Any]) -> str:
    warehouses = dic[ErcKey.whs]
    index = match_dict_by_key_value(warehouses, "id", 5)
    if index == -1:
        raise ValueError(
            f'! (ERC) Не найден ключ "5" в словарях "whs" продукта '
            f"[{dic[ErcKey.code]}] {dic[ErcKey.gname]}"
        )
    return warehouses[index]["q"]


def erc_avail_str(dic: dict[str, Any]) -> str:
    availability = []
    for stock_dic in dic[ErcKey.whs]:
        if stock_dic["q"] != "0":
            availability.append(f"{stock_dic['id']}:{stock_dic['q']}")
    if int(dic[ErcKey.reserve]) > 0:
        availability.append(f"R:{dic[ErcKey.reserve]}")
    return ", ".join(availability)


def erc_on_stock(dic: dict[str, Any]) -> bool:
    return bool(dic[ErcKey.stock] or erc_whs5(dic) != "0")


def erc_warranty_unit(dic: dict[str, Any]) -> str:
    return {
        "1": "D",
        "2": "M",
        "3": "Y",
    }.get(dic[ErcKey.warrunit], "")


def erc_on_the_way(dic: dict[str, Any]) -> bool:
    return bool(dic[ErcKey.isTransitU] or dic[ErcKey.isTransitW] or dic[ErcKey.isTransitY])


def erc_discount(dic: dict[str, Any]) -> bool:
    availability = erc_avail_str(dic)
    return "44:" in availability or "55:" in availability or dic[ErcKey.vendor] == "!Розпродаж"


def erc_part_url(dic: dict[str, Any]) -> str:
    return ERC_INT_DESC_URL_PATTERN.format(safe_url(dic[ErcKey.code].strip()))


erc_to_own = {
    OwnKey.DistName: lambda dic: ERC_DIST_MARK,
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
    OwnKey.NoMinOrd: lambda dic: dic[ErcKey.subCategoryId] in ERC_NO_MIN_ORDER_CATEGORY_LIST,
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

# Backward-compatible short names.
erc = erc_descriptor
erc_cvt = erc_to_own
