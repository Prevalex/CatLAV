from __future__ import annotations

from helpers import gen_part_uid, is_ean, is_upc

from supplier_config.common import OwnKey

from .helpers import asb_no_min_order, asb_on_stock, asb_part_name, asb_warranty_unit
from .schema import TAG, AsbKey


asb_to_own = {
    OwnKey.DistName: lambda dic: TAG,
    OwnKey.DistCode: lambda dic: dic[AsbKey.WIC],
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[AsbKey.WIC]),
    OwnKey.EAN: lambda dic: dic[AsbKey.EAN] if is_ean(dic[AsbKey.EAN]) else "",
    OwnKey.UPC: lambda dic: dic[AsbKey.EAN] if is_upc(dic[AsbKey.EAN]) else "",
    OwnKey.OnStock: asb_on_stock,
    OwnKey.PartNum: lambda dic: dic[AsbKey.WIC],
    OwnKey.PartName: asb_part_name,
    OwnKey.Vendor: lambda dic: dic[AsbKey.VENDOR_NAME].strip(),
    OwnKey.NetPrice: lambda dic: dic[AsbKey.MY_PRICE] or 0.0,
    OwnKey.UahPrice: lambda dic: None,  # заполняется позже
    OwnKey.NetIsUAH: lambda dic: dic[AsbKey.CURRENCY_CODE] == "UAH",
    OwnKey.RrpPrice: lambda dic: dic[AsbKey.RETAIL_PRICE] or 0.0,
    OwnKey.RrpIsUAH: lambda dic: dic[AsbKey.CURRENCY_CODE] == "UAH",
    OwnKey.RrpCtrl: lambda dic: False,
    OwnKey.WarrTerm: lambda dic: dic[AsbKey.WARRANTYTERM],
    OwnKey.WarrUnit: asb_warranty_unit,
    OwnKey.OnTheWay: lambda dic: False,
    OwnKey.Discount: lambda dic: False,
    OwnKey.DistRate: lambda dic: 0.0,
    OwnKey.NoMinOrd: asb_no_min_order,
    OwnKey.Avail: lambda dic: dic[AsbKey.AVAIL],
    OwnKey.WrHouse: lambda dic: "",
    OwnKey.PartURL: lambda dic: dic[AsbKey.PRODUCT_CARD],
    OwnKey.PictUrl: lambda dic: dic[AsbKey.SMALL_IMAGE],
    OwnKey.GroupID: lambda dic: [dic[AsbKey.GROUP_ID]],
    OwnKey.GroupNam: lambda dic: dic[AsbKey.GROUP_NAME],  # будет перезаписан при обработке extended_info
    OwnKey.SrcIndex: lambda dic: "",
}
