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
    OwnKey.DistName: lambda dic: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic: dic[SupplierKey.code].strip().upper(),
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[SupplierKey.code]),
    OwnKey.EAN: lambda dic: dic[SupplierKey.ean] if is_ean(dic[SupplierKey.ean]) else "",
    OwnKey.UPC: lambda dic: dic[SupplierKey.upc] if is_upc(dic[SupplierKey.upc]) else "",
    OwnKey.OnStock: erc_on_stock,
    OwnKey.PartNum: lambda dic: dic[SupplierKey.code].strip().upper(),
    OwnKey.PartName: lambda dic: _str(dic[SupplierKey.gname]),
    OwnKey.Vendor: lambda dic: dic[SupplierKey.vendor].strip(),
    OwnKey.NetPrice: lambda dic: dic[SupplierKey.sprice],
    OwnKey.UahPrice: lambda dic: None,
    OwnKey.NetIsUAH: lambda dic: dic[SupplierKey.ddp] != 0,
    OwnKey.RrpPrice: lambda dic: dic[SupplierKey.RRP_UAH],
    OwnKey.RrpIsUAH: lambda dic: True,
    OwnKey.RrpCtrl: lambda dic: dic[SupplierKey.monitor],
    OwnKey.WarrTerm: lambda dic: dic[SupplierKey.warr],
    OwnKey.WarrUnit: erc_warranty_unit,
    OwnKey.OnTheWay: erc_on_the_way,
    OwnKey.Discount: erc_discount,
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: lambda dic: (
        dic[SupplierKey.subCategoryId] in ERC_NO_MIN_ORDER_CATEGORY_LIST
    ),
    OwnKey.Avail: erc_avail_str,
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: erc_part_url,
    OwnKey.PictUrl: lambda dic: dic[SupplierKey.pic],
    OwnKey.GroupID: lambda dic: dic[SupplierKey.subCategoryId].split("."),
    OwnKey.GroupNam: lambda dic: dic[SupplierKey.subcategory],
    OwnKey.SrcIndex: lambda dic: "",
}

