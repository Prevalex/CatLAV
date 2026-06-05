from __future__ import annotations

from helpers import _str, gen_part_uid, is_ean, is_upc

from supplier_config.common import OwnKey

from .helpers import ASB_NO_MIN_ORDER_CATEGORY_LIST, ASB_ON_STOCK

from .schema import TAG, AsbKey
#

asb_to_own = {
    OwnKey.DistName: lambda dic: TAG,

    OwnKey.DistCode: lambda dic: dic[AsbKey.WIC],
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[AsbKey.WIC]),
    OwnKey.EAN: lambda dic: dic[AsbKey.EAN] if is_ean(dic[AsbKey.EAN]) else "",
    OwnKey.UPC: lambda dic: dic[AsbKey.EAN] if is_upc(dic[AsbKey.EAN]) else "",
    OwnKey.OnStock: lambda dic: True if ((dic[AsbKey.AVAIL] in ASB_ON_STOCK) and dic[AsbKey.MY_PRICE]) else False,
    OwnKey.PartNum: lambda dic: dic[AsbKey.WIC],

    # Меняем записи вида 14.1"(1366*768) на 14.1" (1366*768)
    OwnKey.PartName: lambda dic: re.sub(r'(\")\(', (lambda m: m.group(1) + ' ('), _str(dic[AsbKey.DESCRIPTION])),

    OwnKey.Vendor: lambda dic: dic[AsbKey.VENDOR_NAME].strip(), #.split(maxsplit=1)[0],
    OwnKey.NetPrice: lambda dic: float(dic[AsbKey.MY_PRICE]) if dic[AsbKey.MY_PRICE] else 0.0,
    OwnKey.UahPrice: lambda dic: None, # заполняется позже
    OwnKey.NetIsUAH: lambda dic: True if dic[AsbKey.CURRENCY_CODE] == 'UAH' else False,
    OwnKey.RrpPrice: lambda dic: float(dic[AsbKey.RETAIL_PRICE]) if dic[AsbKey.RETAIL_PRICE] else 0.0,
    OwnKey.RrpIsUAH: lambda dic: True if dic[AsbKey.CURRENCY_CODE] == 'UAH' else False,
    OwnKey.RrpCtrl: lambda dic: False,
    OwnKey.WarrTerm: lambda dic: dic[AsbKey.WARRANTYTERM],
    OwnKey.WarrUnit: lambda dic: '' if dic[AsbKey.WARRANTYTERM] is None else 'lifetime' if dic[AsbKey.WARRANTYTERM] in '999999' else 'M',
    OwnKey.OnTheWay: lambda dic: False,
    OwnKey.Discount: lambda dic: False,
    OwnKey.DistRate: lambda dic: 0.0000,
    OwnKey.NoMinOrd: lambda dic: True if dic[AsbKey.GROUP_NAME] in ASB_NO_MIN_ORDER_CATEGORY_LIST else False,
    #OwnKey.stock_id: lambda dic: 0,
    OwnKey.Avail: lambda dic: dic[AsbKey.AVAIL],
    OwnKey.WrHouse: lambda dic: '',
    OwnKey.PartURL: lambda dic: dic[AsbKey.PRODUCT_CARD],
    OwnKey.PictUrl: lambda dic: dic[AsbKey.SMALL_IMAGE],
    OwnKey.GroupID: lambda dic: [dic[AsbKey.GROUP_ID]],
    OwnKey.GroupNam: lambda dic: dic[AsbKey.GROUP_NAME],  # будет перезаписан при обработке extended_info
    OwnKey.SrcIndex: lambda dic: '',
}
