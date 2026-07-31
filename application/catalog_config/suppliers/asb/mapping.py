from __future__ import annotations

from catlav.helpers import gen_part_uid, is_ean, is_upc

from ...schema import OwnKey

from .helpers import asb_no_min_order, asb_on_stock, asb_part_name, asb_warranty_unit
from .schema import SUPPLIER_NAME, SupplierKey


supplier_to_own = {
    OwnKey.DistName: lambda dic: SUPPLIER_NAME,
    OwnKey.DistCode: lambda dic: dic[SupplierKey.WIC],
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[SupplierKey.WIC]),
    OwnKey.EAN: lambda dic: dic[SupplierKey.EAN] if is_ean(dic[SupplierKey.EAN]) else "",
    OwnKey.UPC: lambda dic: dic[SupplierKey.EAN] if is_upc(dic[SupplierKey.EAN]) else "",
    OwnKey.OnStock: asb_on_stock,
    OwnKey.PartNum: lambda dic: dic[SupplierKey.WIC],
    OwnKey.PartName: asb_part_name,
    OwnKey.Vendor: lambda dic: dic[SupplierKey.VENDOR_NAME].strip(),
    OwnKey.NetPrice: lambda dic: dic[SupplierKey.MY_PRICE] or 0.0,
    OwnKey.UahPrice: lambda dic: None,  # заполняется позже
    OwnKey.NetIsUAH: lambda dic: dic[SupplierKey.CURRENCY_CODE] == "UAH",
    OwnKey.RrpPrice: lambda dic: dic[SupplierKey.RETAIL_PRICE] or 0.0,
    OwnKey.RrpIsUAH: lambda dic: dic[SupplierKey.CURRENCY_CODE] == "UAH",
    OwnKey.RrpCtrl: lambda dic: False,
    OwnKey.WarrTerm: lambda dic: dic[SupplierKey.WARRANTYTERM],
    OwnKey.WarrUnit: asb_warranty_unit,
    OwnKey.OnTheWay: lambda dic: False,
    OwnKey.Discount: lambda dic: False,
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: asb_no_min_order,
    OwnKey.Avail: lambda dic: dic[SupplierKey.AVAIL],
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: lambda dic: dic[SupplierKey.PRODUCT_CARD],
    OwnKey.PictUrl: lambda dic: dic[SupplierKey.SMALL_IMAGE],
    OwnKey.GroupID: lambda dic: [dic[SupplierKey.GROUP_ID]],
    OwnKey.GroupNam: lambda dic: dic[SupplierKey.GROUP_NAME],  # будет перезаписан при обработке extended_info
    OwnKey.SrcIndex: lambda dic: "",
}
