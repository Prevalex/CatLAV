from __future__ import annotations

from catlav.helpers import _str, gen_part_uid, is_ean, is_upc

from ...schema import OwnKey

from .helpers import (
    ERC_NO_MIN_ORDER_CATEGORY_LIST,
    erc_avail_str,
    erc_discount,
    erc_on_stock,
    erc_on_the_way,
    erc_part_url,
    erc_warranty_unit,
)
from .schema import SUPPLIER_NAME, SupplierKey


supplier_to_own = {
    OwnKey.DistName: lambda dic, context: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic, context: dic[SupplierKey.code].strip().upper(),
    OwnKey.ShortUID: lambda dic, context: gen_part_uid(dic[SupplierKey.code]),
    OwnKey.EAN: lambda dic, context: dic[SupplierKey.ean] if is_ean(dic[SupplierKey.ean]) else "",
    OwnKey.UPC: lambda dic, context: dic[SupplierKey.upc] if is_upc(dic[SupplierKey.upc]) else "",
    OwnKey.OnStock: lambda record, context: erc_on_stock(record),
    OwnKey.PartNum: lambda dic, context: dic[SupplierKey.code].strip().upper(),
    OwnKey.PartName: lambda dic, context: _str(dic[SupplierKey.gname]),
    OwnKey.Vendor: lambda dic, context: dic[SupplierKey.vendor].strip(),
    OwnKey.NetPrice: lambda dic, context: dic[SupplierKey.sprice],
    OwnKey.UahPrice: lambda dic, context: None,
    OwnKey.NetIsUAH: lambda dic, context: dic[SupplierKey.ddp] != 0,
    OwnKey.RrpPrice: lambda dic, context: dic[SupplierKey.RRP_UAH],
    OwnKey.RrpIsUAH: lambda dic, context: True,
    OwnKey.RrpCtrl: lambda dic, context: dic[SupplierKey.monitor],
    OwnKey.WarrTerm: lambda dic, context: dic[SupplierKey.warr],
    OwnKey.WarrUnit: lambda record, context: erc_warranty_unit(record),
    OwnKey.OnTheWay: lambda record, context: erc_on_the_way(record),
    OwnKey.Discount: lambda record, context: erc_discount(record),
    OwnKey.DistRate: lambda dic, context: 0.0,
    OwnKey.NoMinOrd: lambda dic, context: (
        dic[SupplierKey.subCategoryId] in ERC_NO_MIN_ORDER_CATEGORY_LIST
    ),
    OwnKey.Avail: lambda record, context: erc_avail_str(record),
    OwnKey.WrHouse: lambda dic, context: "",
    OwnKey.PartURL: lambda record, context: erc_part_url(record),
    OwnKey.PictUrl: lambda dic, context: dic[SupplierKey.pic],
    OwnKey.GroupID: lambda dic, context: dic[SupplierKey.subCategoryId].split("."),
    OwnKey.GroupNam: lambda dic, context: dic[SupplierKey.subcategory],
    OwnKey.SrcIndex: lambda dic, context: "",
}

