from __future__ import annotations

from helpers import _str, gen_part_uid, is_ean, is_upc

from supplier_config.common import OwnKey

from .helpers import (
    ERC_NO_MIN_ORDER_CATEGORY_LIST,
    erc_avail_str,
    erc_discount,
    erc_on_stock,
    erc_on_the_way,
    erc_part_url,
    erc_warranty_unit,
)
from .schema import TAG, ErcKey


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
