from __future__ import annotations

from enum import StrEnum
from types import NoneType
from typing import Any

from supplier_config.converters import (
    to_bool,
    to_bool_none,
    to_float,
    to_float_none,
    to_int,
    to_int_none,
    to_str,
    to_str_none,
)

from supplier_config.common import (
    FieldSpec,
    ProductDescriptor,
    xl_cell_type_float,
    xl_cell_type_gen,
    xl_cell_type_int,
)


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
    ErcKey.vendorId: FieldSpec(ErcKey.vendorId, float, to_float, xl_cell_type_float, "", False),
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
    ErcKey.ean: FieldSpec(ErcKey.ean, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.bar: FieldSpec(ErcKey.bar, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.upc: FieldSpec(ErcKey.upc, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.declar: FieldSpec(ErcKey.declar, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.tnvd: FieldSpec(ErcKey.tnvd, str, to_str, xl_cell_type_gen, "", False),
    ErcKey.cert: FieldSpec(ErcKey.cert, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    ErcKey.warr: FieldSpec(ErcKey.warr, int, to_int, xl_cell_type_int, "", False),
    ErcKey.warrunit: FieldSpec(ErcKey.warrunit, int, to_int, xl_cell_type_int, "", False),
    ErcKey.addwarrN: FieldSpec(ErcKey.addwarrN, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    ErcKey.addwarrU: FieldSpec(ErcKey.addwarrU, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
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
    ErcKey.country: FieldSpec(ErcKey.country, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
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
    ErcKey.actions: FieldSpec(ErcKey.actions, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    ErcKey.isMarked: FieldSpec(ErcKey.isMarked, bool, to_bool, xl_cell_type_gen, "", False),
}

erc_descriptor = ProductDescriptor(ERC_FIELDS)
