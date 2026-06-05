from __future__ import annotations

from helpers import _str, gen_part_uid, is_ean, is_upc

from supplier_config.common import OwnKey
from supplier_config.converters import to_bool

from .helpers import _mti_n, mti_avail_str, MTI_NO_MIN_ORDER_CATEGORY_LIST, MTI_NOTEBOOK_CAT
from .schema import TAG, MtiKey


mti_to_own = {
    OwnKey.DistName: lambda dic: TAG,
    OwnKey.DistCode: lambda dic: str(dic[MtiKey.mticode]).strip(),
    OwnKey.ShortUID: lambda dic: gen_part_uid(
        dic[MtiKey.mticode], dic[MtiKey.variants]
    ),
    OwnKey.EAN: lambda dic: dic[MtiKey.barcode] if is_ean(dic[MtiKey.barcode]) else "",
    OwnKey.UPC: lambda dic: dic[MtiKey.barcode] if is_upc(dic[MtiKey.barcode]) else "",
    OwnKey.OnStock: lambda dic: dic[MtiKey.store] != "0",
    OwnKey.PartNum: lambda dic: (
        dic[MtiKey.partnum].strip().upper()
        if dic[MtiKey.partnum]
        else dic[MtiKey.model].strip().upper()
        if dic[MtiKey.model]
        else dic[MtiKey.prodname_invoice]
    ),
    OwnKey.PartName: lambda dic: (
        _mti_n(_str(dic[MtiKey.prodname]))
        if dic[MtiKey.productgroup_id] == MTI_NOTEBOOK_CAT
        else _str(dic[MtiKey.prodname])
    ),
    OwnKey.Vendor: lambda dic: dic[MtiKey.brand].strip(),  # .split(maxsplit=1)[0],
    OwnKey.NetPrice: lambda dic: float(dic[MtiKey.price_uah_order]),
    OwnKey.UahPrice: lambda dic: None,  # заполняется позже
    OwnKey.NetIsUAH: lambda dic: True,
    OwnKey.RrpPrice: lambda dic: float(dic[MtiKey.rrp]),
    OwnKey.RrpIsUAH: lambda dic: True,
    OwnKey.RrpCtrl: lambda dic: to_bool(dic[MtiKey.rrp_control]),
    OwnKey.WarrTerm: lambda dic: dic[MtiKey.guarantee],
    OwnKey.WarrUnit: lambda dic: "M",
    OwnKey.OnTheWay: lambda dic: False,
    OwnKey.Discount: lambda dic: bool(dic[MtiKey.variants]),
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: lambda dic: dic[MtiKey.productgroup_id] in MTI_NO_MIN_ORDER_CATEGORY_LIST,
    OwnKey.Avail: mti_avail_str,
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: lambda dic: "https://url",
    OwnKey.PictUrl: lambda dic: "https://url",
    OwnKey.GroupID: lambda dic: (
        [dic[MtiKey.productgroup_id]] if dic[MtiKey.productgroup_id] else []
    ),
    OwnKey.GroupNam: lambda dic: "N/A",  # Будет заполнен при применении extended info
    OwnKey.SrcIndex: lambda dic: "",
}
