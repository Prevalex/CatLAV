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


SUPPLIER_NAME = "erc"


class SupplierKey(StrEnum):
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


SUPPLIER_FIELDS = {
    SupplierKey.vendorId: FieldSpec(SupplierKey.vendorId, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.vendor: FieldSpec(SupplierKey.vendor, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.categoryId: FieldSpec(SupplierKey.categoryId, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.category: FieldSpec(SupplierKey.category, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.subCategoryId: FieldSpec(SupplierKey.subCategoryId, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.subcategory: FieldSpec(SupplierKey.subcategory, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.code: FieldSpec(SupplierKey.code, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.gname: FieldSpec(SupplierKey.gname, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.sprice: FieldSpec(SupplierKey.sprice, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.promoRIC: FieldSpec(SupplierKey.promoRIC, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.datefrom: FieldSpec(SupplierKey.datefrom, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.dateto: FieldSpec(SupplierKey.dateto, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.ddp: FieldSpec(SupplierKey.ddp, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.vat: FieldSpec(SupplierKey.vat, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.pic: FieldSpec(SupplierKey.pic, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.ean: FieldSpec(SupplierKey.ean, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.bar: FieldSpec(SupplierKey.bar, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.upc: FieldSpec(SupplierKey.upc, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.declar: FieldSpec(SupplierKey.declar, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.tnvd: FieldSpec(SupplierKey.tnvd, str, to_str, xl_cell_type_gen, "", False),
    SupplierKey.cert: FieldSpec(SupplierKey.cert, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.warr: FieldSpec(SupplierKey.warr, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.warrunit: FieldSpec(SupplierKey.warrunit, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.addwarrN: FieldSpec(SupplierKey.addwarrN, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    SupplierKey.addwarrU: FieldSpec(SupplierKey.addwarrU, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.addwarrT: FieldSpec(SupplierKey.addwarrT, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.width: FieldSpec(SupplierKey.width, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    SupplierKey.height: FieldSpec(SupplierKey.height, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    SupplierKey.depth: FieldSpec(SupplierKey.depth, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    SupplierKey.weight: FieldSpec(SupplierKey.weight, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.volume: FieldSpec(SupplierKey.volume, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.RRP_UAH: FieldSpec(SupplierKey.RRP_UAH, float, to_float, xl_cell_type_float, "", False),
    SupplierKey.monitor: FieldSpec(SupplierKey.monitor, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.serialControl: FieldSpec(SupplierKey.serialControl, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.isaction: FieldSpec(SupplierKey.isaction, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.country: FieldSpec(SupplierKey.country, (str, NoneType), to_str_none, xl_cell_type_gen, "", False),
    SupplierKey.whs: FieldSpec(SupplierKey.whs, Any, None, xl_cell_type_gen, "", False),
    SupplierKey.stock: FieldSpec(SupplierKey.stock, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.reserve: FieldSpec(SupplierKey.reserve, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.quantityinbox: FieldSpec(SupplierKey.quantityinbox, int, to_int, xl_cell_type_int, "", False),
    SupplierKey.isNewWare: FieldSpec(SupplierKey.isNewWare, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.isAllreadyExistWare: FieldSpec(SupplierKey.isAllreadyExistWare, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.isNotmakingWare: FieldSpec(SupplierKey.isNotmakingWare, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.isTransitU: FieldSpec(SupplierKey.isTransitU, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.isTransitW: FieldSpec(SupplierKey.isTransitW, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.isTransitY: FieldSpec(SupplierKey.isTransitY, bool, to_bool, xl_cell_type_gen, "", False),
    SupplierKey.actions: FieldSpec(SupplierKey.actions, (int, NoneType), to_int_none, xl_cell_type_gen, "", False),
    SupplierKey.isMarked: FieldSpec(SupplierKey.isMarked, bool, to_bool, xl_cell_type_gen, "", False),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)
