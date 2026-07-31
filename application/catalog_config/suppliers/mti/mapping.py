from __future__ import annotations

from catlav.helpers import _str, gen_part_uid, is_ean, is_upc

from catlav.converters import to_bool

from ...schema import OwnKey

from .helpers import _mti_n, mti_avail_str, MTI_NO_MIN_ORDER_CATEGORY_LIST, MTI_NOTEBOOK_CAT
from .schema import SUPPLIER_NAME, SupplierKey


supplier_to_own = {
    OwnKey.DistName: lambda dic: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic: str(dic[SupplierKey.mticode]).strip(),
    OwnKey.ShortUID: lambda dic: gen_part_uid(
        dic[SupplierKey.mticode], dic[SupplierKey.variants]
    ),
    OwnKey.EAN: lambda dic: dic[SupplierKey.barcode] if is_ean(dic[SupplierKey.barcode]) else "",
    OwnKey.UPC: lambda dic: dic[SupplierKey.barcode] if is_upc(dic[SupplierKey.barcode]) else "",
    OwnKey.OnStock: lambda dic: dic[SupplierKey.store] != "0",
    OwnKey.PartNum: lambda dic: (
        dic[SupplierKey.partnum].strip().upper()
        if dic[SupplierKey.partnum]
        else dic[SupplierKey.model].strip().upper()
        if dic[SupplierKey.model]
        else dic[SupplierKey.prodname_invoice]
    ),
    OwnKey.PartName: lambda dic: (
        _mti_n(_str(dic[SupplierKey.prodname]))
        if dic[SupplierKey.productgroup_id] == MTI_NOTEBOOK_CAT
        else _str(dic[SupplierKey.prodname])
    ),
    OwnKey.Vendor: lambda dic: dic[SupplierKey.brand].strip(),  # .split(maxsplit=1)[0],
    OwnKey.NetPrice: lambda dic: float(dic[SupplierKey.price_uah_order]),
    OwnKey.UahPrice: lambda dic: None,  # заполняется позже
    OwnKey.NetIsUAH: lambda dic: True,
    OwnKey.RrpPrice: lambda dic: float(dic[SupplierKey.rrp]),
    OwnKey.RrpIsUAH: lambda dic: True,
    OwnKey.RrpCtrl: lambda dic: to_bool(dic[SupplierKey.rrp_control]),
    OwnKey.WarrTerm: lambda dic: dic[SupplierKey.guarantee],
    OwnKey.WarrUnit: lambda dic: "M",
    OwnKey.OnTheWay: lambda dic: False,
    OwnKey.Discount: lambda dic: bool(dic[SupplierKey.variants]),
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: lambda dic: dic[SupplierKey.productgroup_id] in MTI_NO_MIN_ORDER_CATEGORY_LIST,
    OwnKey.Avail: mti_avail_str,
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: lambda dic: "https://url",
    OwnKey.PictUrl: lambda dic: "https://url",
    OwnKey.GroupID: lambda dic: (
        [dic[SupplierKey.productgroup_id]] if dic[SupplierKey.productgroup_id] else []
    ),
    OwnKey.GroupNam: lambda dic: "N/A",  # Будет заполнен при применении extended info
    OwnKey.SrcIndex: lambda dic: "",
}
