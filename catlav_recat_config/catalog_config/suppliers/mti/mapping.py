from __future__ import annotations

from catlav.helpers import _str, gen_part_uid, is_ean, is_upc

from catlav.converters import to_bool

from ...schema import OwnKey

from .helpers import _mti_n, mti_avail_str, MTI_NO_MIN_ORDER_CATEGORY_LIST, MTI_NOTEBOOK_CAT
from .schema import SUPPLIER_NAME, SupplierKey


supplier_to_own = {
    OwnKey.DistName: lambda dic, context: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic, context: str(dic[SupplierKey.mticode]).strip(),
    OwnKey.ShortUID: lambda dic, context: gen_part_uid(
        dic[SupplierKey.mticode], dic[SupplierKey.variants]
    ),
    OwnKey.EAN: lambda dic, context: dic[SupplierKey.barcode] if is_ean(dic[SupplierKey.barcode]) else "",
    OwnKey.UPC: lambda dic, context: dic[SupplierKey.barcode] if is_upc(dic[SupplierKey.barcode]) else "",
    OwnKey.OnStock: lambda dic, context: dic[SupplierKey.store] != "0",
    OwnKey.PartNum: lambda dic, context: (
        dic[SupplierKey.partnum].strip().upper()
        if dic[SupplierKey.partnum]
        else dic[SupplierKey.model].strip().upper()
        if dic[SupplierKey.model]
        else dic[SupplierKey.prodname_invoice]
    ),
    OwnKey.PartName: lambda dic, context: (
        _mti_n(_str(dic[SupplierKey.prodname]))
        if dic[SupplierKey.productgroup_id] == MTI_NOTEBOOK_CAT
        else _str(dic[SupplierKey.prodname])
    ),
    OwnKey.Vendor: lambda dic, context: dic[SupplierKey.brand].strip(),
    OwnKey.NetPrice: lambda dic, context: float(dic[SupplierKey.price_uah_order]),
    OwnKey.UahPrice: lambda dic, context: None,
    OwnKey.NetIsUAH: lambda dic, context: True,
    OwnKey.RrpPrice: lambda dic, context: float(dic[SupplierKey.rrp]),
    OwnKey.RrpIsUAH: lambda dic, context: True,
    OwnKey.RrpCtrl: lambda dic, context: to_bool(dic[SupplierKey.rrp_control]),
    OwnKey.WarrTerm: lambda dic, context: dic[SupplierKey.guarantee],
    OwnKey.WarrUnit: lambda dic, context: "M",
    OwnKey.OnTheWay: lambda dic, context: False,
    OwnKey.Discount: lambda dic, context: bool(dic[SupplierKey.variants]),
    OwnKey.DistRate: lambda dic, context: 0.0,
    OwnKey.NoMinOrd: lambda dic, context: dic[SupplierKey.productgroup_id] in MTI_NO_MIN_ORDER_CATEGORY_LIST,
    OwnKey.Avail: lambda record, context: mti_avail_str(record),
    OwnKey.WrHouse: lambda dic, context: "",
    OwnKey.PartURL: lambda dic, context: "https://url",
    OwnKey.PictUrl: lambda dic, context: "https://url",
    OwnKey.GroupID: lambda dic, context: (
        [dic[SupplierKey.productgroup_id]] if dic[SupplierKey.productgroup_id] else []
    ),
    OwnKey.GroupNam: lambda dic, context: "N/A",
    OwnKey.SrcIndex: lambda dic, context: "",
}

