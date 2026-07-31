from __future__ import annotations

from catlav.helpers import gen_part_uid, is_ean, is_upc

from ...schema import OwnKey

from .helpers import (
    MUK_PLACEHOLDER_URL,
    muk_group_name,
    muk_no_min_order,
    muk_on_the_way,
    muk_part_name,
)
from .schema import SUPPLIER_NAME, SupplierKey


supplier_to_own = {
    OwnKey.DistName: lambda dic: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic: dic[SupplierKey.GUID],
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[SupplierKey.GUID]),
    OwnKey.EAN: lambda dic: dic[SupplierKey.EAN] if is_ean(dic[SupplierKey.EAN]) else "",
    OwnKey.UPC: lambda dic: dic[SupplierKey.EAN] if is_upc(dic[SupplierKey.EAN]) else "",
    OwnKey.OnStock: lambda dic: dic[SupplierKey.AVAILABLE] == "Y",
    OwnKey.PartNum: lambda dic: dic[SupplierKey.PART_NUMBER].strip().upper(),
    OwnKey.PartName: muk_part_name,
    OwnKey.Vendor: lambda dic: dic[SupplierKey.VENDOR].strip(),
    OwnKey.NetPrice: lambda dic: dic[SupplierKey.PRICE_DILER],
    OwnKey.UahPrice: lambda dic: None,  # заполняется позже
    OwnKey.NetIsUAH: lambda dic: False,
    OwnKey.RrpPrice: lambda dic: dic[SupplierKey.PRICE_RETAIL],
    OwnKey.RrpIsUAH: lambda dic: False,
    OwnKey.RrpCtrl: lambda dic: False,
    OwnKey.WarrTerm: lambda dic: dic[SupplierKey.WARRANTY],
    OwnKey.WarrUnit: lambda dic: "M",
    OwnKey.OnTheWay: muk_on_the_way,
    OwnKey.Discount: lambda dic: False,
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: muk_no_min_order,
    OwnKey.Avail: lambda dic: dic[SupplierKey.QUANTITY],
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: lambda dic: MUK_PLACEHOLDER_URL,
    OwnKey.PictUrl: lambda dic: MUK_PLACEHOLDER_URL,
    OwnKey.GroupID: lambda dic: [dic[SupplierKey.KOD1_GUID], dic[SupplierKey.KOD2_GUID], dic[SupplierKey.KOD3_GUID]],
    OwnKey.GroupNam: muk_group_name,
    OwnKey.SrcIndex: lambda dic: "",
}
