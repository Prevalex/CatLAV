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
    OwnKey.DistName: lambda dic, context: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic, context: dic[SupplierKey.GUID],
    OwnKey.ShortUID: lambda dic, context: gen_part_uid(dic[SupplierKey.GUID]),
    OwnKey.EAN: lambda dic, context: dic[SupplierKey.EAN] if is_ean(dic[SupplierKey.EAN]) else "",
    OwnKey.UPC: lambda dic, context: dic[SupplierKey.EAN] if is_upc(dic[SupplierKey.EAN]) else "",
    OwnKey.OnStock: lambda dic, context: dic[SupplierKey.AVAILABLE] == "Y",
    OwnKey.PartNum: lambda dic, context: dic[SupplierKey.PART_NUMBER].strip().upper(),
    OwnKey.PartName: lambda record, context: muk_part_name(record),
    OwnKey.Vendor: lambda dic, context: dic[SupplierKey.VENDOR].strip(),
    OwnKey.NetPrice: lambda dic, context: dic[SupplierKey.PRICE_DILER],
    OwnKey.UahPrice: lambda dic, context: None,
    OwnKey.NetIsUAH: lambda dic, context: False,
    OwnKey.RrpPrice: lambda dic, context: dic[SupplierKey.PRICE_RETAIL],
    OwnKey.RrpIsUAH: lambda dic, context: False,
    OwnKey.RrpCtrl: lambda dic, context: False,
    OwnKey.WarrTerm: lambda dic, context: dic[SupplierKey.WARRANTY],
    OwnKey.WarrUnit: lambda dic, context: "M",
    OwnKey.OnTheWay: lambda record, context: muk_on_the_way(record),
    OwnKey.Discount: lambda dic, context: False,
    OwnKey.DistRate: lambda dic, context: 0.0,
    OwnKey.NoMinOrd: lambda record, context: muk_no_min_order(record),
    OwnKey.Avail: lambda dic, context: dic[SupplierKey.QUANTITY],
    OwnKey.WrHouse: lambda dic, context: "",
    OwnKey.PartURL: lambda dic, context: MUK_PLACEHOLDER_URL,
    OwnKey.PictUrl: lambda dic, context: MUK_PLACEHOLDER_URL,
    OwnKey.GroupID: lambda dic, context: [dic[SupplierKey.KOD1_GUID], dic[SupplierKey.KOD2_GUID], dic[SupplierKey.KOD3_GUID]],
    OwnKey.GroupNam: lambda record, context: muk_group_name(record),
    OwnKey.SrcIndex: lambda dic, context: "",
}

