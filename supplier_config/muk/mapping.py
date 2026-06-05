from __future__ import annotations

from helpers import gen_part_uid, is_ean, is_upc

from supplier_config.common import OwnKey

from .helpers import (
    MUK_PLACEHOLDER_URL,
    muk_group_name,
    muk_no_min_order,
    muk_on_the_way,
    muk_part_name,
)
from .schema import TAG, MukKey


muk_to_own = {
    OwnKey.DistName: lambda dic: TAG,
    OwnKey.DistCode: lambda dic: dic[MukKey.GUID],
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[MukKey.GUID]),
    OwnKey.EAN: lambda dic: dic[MukKey.EAN] if is_ean(dic[MukKey.EAN]) else "",
    OwnKey.UPC: lambda dic: dic[MukKey.EAN] if is_upc(dic[MukKey.EAN]) else "",
    OwnKey.OnStock: lambda dic: dic[MukKey.AVAILABLE] == "Y",
    OwnKey.PartNum: lambda dic: dic[MukKey.PART_NUMBER].strip().upper(),
    OwnKey.PartName: muk_part_name,
    OwnKey.Vendor: lambda dic: dic[MukKey.VENDOR].strip(),
    OwnKey.NetPrice: lambda dic: dic[MukKey.PRICE_DILER],
    OwnKey.UahPrice: lambda dic: None,  # заполняется позже
    OwnKey.NetIsUAH: lambda dic: False,
    OwnKey.RrpPrice: lambda dic: dic[MukKey.PRICE_RETAIL],
    OwnKey.RrpIsUAH: lambda dic: False,
    OwnKey.RrpCtrl: lambda dic: False,
    OwnKey.WarrTerm: lambda dic: dic[MukKey.WARRANTY],
    OwnKey.WarrUnit: lambda dic: "M",
    OwnKey.OnTheWay: muk_on_the_way,
    OwnKey.Discount: lambda dic: False,
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: muk_no_min_order,
    OwnKey.Avail: lambda dic: dic[MukKey.QUANTITY],
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: lambda dic: MUK_PLACEHOLDER_URL,
    OwnKey.PictUrl: lambda dic: MUK_PLACEHOLDER_URL,
    OwnKey.GroupID: lambda dic: [dic[MukKey.KOD1_GUID], dic[MukKey.KOD2_GUID], dic[MukKey.KOD3_GUID]],
    OwnKey.GroupNam: muk_group_name,
    OwnKey.SrcIndex: lambda dic: "",
}
