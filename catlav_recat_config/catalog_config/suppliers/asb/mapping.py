from __future__ import annotations

from catlav.helpers import gen_part_uid, is_ean, is_upc

from ...schema import OwnKey

from .helpers import asb_no_min_order, asb_on_stock, asb_part_name, asb_warranty_unit
from .schema import SUPPLIER_NAME, SupplierKey


supplier_to_own = {
    OwnKey.DistName: lambda dic, context: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic, context: dic[SupplierKey.WIC],
    OwnKey.ShortUID: lambda dic, context: gen_part_uid(dic[SupplierKey.WIC]),
    OwnKey.EAN: lambda dic, context: dic[SupplierKey.EAN] if is_ean(dic[SupplierKey.EAN]) else "",
    OwnKey.UPC: lambda dic, context: dic[SupplierKey.EAN] if is_upc(dic[SupplierKey.EAN]) else "",
    OwnKey.OnStock: lambda record, context: asb_on_stock(record),
    OwnKey.PartNum: lambda dic, context: dic[SupplierKey.WIC],
    OwnKey.PartName: lambda record, context: asb_part_name(record),
    OwnKey.Vendor: lambda dic, context: dic[SupplierKey.VENDOR_NAME].strip(),
    OwnKey.NetPrice: lambda dic, context: dic[SupplierKey.MY_PRICE] or 0.0,
    OwnKey.UahPrice: lambda dic, context: None,
    OwnKey.NetIsUAH: lambda dic, context: dic[SupplierKey.CURRENCY_CODE] == "UAH",
    OwnKey.RrpPrice: lambda dic, context: dic[SupplierKey.RETAIL_PRICE] or 0.0,
    OwnKey.RrpIsUAH: lambda dic, context: dic[SupplierKey.CURRENCY_CODE] == "UAH",
    OwnKey.RrpCtrl: lambda dic, context: False,
    OwnKey.WarrTerm: lambda dic, context: dic[SupplierKey.WARRANTYTERM],
    OwnKey.WarrUnit: lambda record, context: asb_warranty_unit(record),
    OwnKey.OnTheWay: lambda dic, context: False,
    OwnKey.Discount: lambda dic, context: False,
    OwnKey.DistRate: lambda dic, context: 0.0,
    OwnKey.NoMinOrd: lambda record, context: asb_no_min_order(record),
    OwnKey.Avail: lambda dic, context: dic[SupplierKey.AVAIL],
    OwnKey.WrHouse: lambda dic, context: "",
    OwnKey.PartURL: lambda dic, context: dic[SupplierKey.PRODUCT_CARD],
    OwnKey.PictUrl: lambda dic, context: dic[SupplierKey.SMALL_IMAGE],
    OwnKey.GroupID: lambda dic, context: [dic[SupplierKey.GROUP_ID]],
    OwnKey.GroupNam: lambda dic, context: dic[SupplierKey.GROUP_NAME],
    OwnKey.SrcIndex: lambda dic, context: "",
}

