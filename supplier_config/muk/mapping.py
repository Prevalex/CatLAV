from __future__ import annotations

from supplier_config.common import OwnKey
from helpers import is_ean, is_upc, gen_part_uid, _str,  GROUP_PATH_SEPARATOR

from .schema import TAG, MukKey

from .helpers import MUK_NO_MIN_ORDER_CATEGORY_LIST

muk_to_own = {
    OwnKey.DistName: lambda dic: TAG,
    OwnKey.DistCode: lambda dic: dic[MukKey.GUID],
    OwnKey.ShortUID: lambda dic: gen_part_uid(dic[MukKey.GUID]),
    OwnKey.EAN: lambda dic: dic[MukKey.EAN] if is_ean(dic[MukKey.EAN]) else "",
    OwnKey.UPC: lambda dic: dic[MukKey.EAN] if is_upc(dic[MukKey.EAN]) else "",
    OwnKey.OnStock: lambda dic: True if (dic[MukKey.AVAILABLE] == 'Y') else False,
    OwnKey.PartNum: lambda dic: dic[MukKey.PART_NUMBER].strip().upper(),
    #OwnKey.pzm_id: lambda dic: '',
    OwnKey.PartName: lambda dic: _str(dic[MukKey.name]),
    OwnKey.Vendor: lambda dic: dic[MukKey.VENDOR].strip(), #.split(maxsplit=1)[0],
    OwnKey.NetPrice: lambda dic: float(dic[MukKey.PRICE_DILER]),
    OwnKey.UahPrice: lambda dic: None, # заполняется позже
    OwnKey.NetIsUAH: lambda dic: False,
    OwnKey.RrpPrice: lambda dic: float(dic[MukKey.PRICE_RETAIL]),
    OwnKey.RrpIsUAH: lambda dic: False,
    OwnKey.RrpCtrl: lambda dic: False,
    OwnKey.WarrTerm: lambda dic: dic[MukKey.WARRANTY],
    OwnKey.WarrUnit: lambda dic: 'M',
    OwnKey.OnTheWay: lambda dic: (dic[MukKey.EXPECTED] != '0') or (dic[MukKey.TRANSIT] != '0'),
    OwnKey.Discount: lambda dic: False,
    OwnKey.DistRate: lambda dic: 00.0000,
    OwnKey.NoMinOrd: lambda dic: True if ((dic[MukKey.KOD1] in MUK_NO_MIN_ORDER_CATEGORY_LIST) or
                                          (dic[MukKey.KOD2] in MUK_NO_MIN_ORDER_CATEGORY_LIST)) else False,
    #OwnKey.stock_id: lambda dic: 0,
    OwnKey.Avail: lambda dic: dic[MukKey.QUANTITY],
    OwnKey.WrHouse: lambda dic: '',
    OwnKey.PartURL: lambda dic: 'https://url',
    OwnKey.PictUrl: lambda dic: 'https://url',
    OwnKey.GroupID: lambda dic: [dic[MukKey.KOD1_GUID], dic[MukKey.KOD2_GUID], dic[MukKey.KOD3_GUID]],
    OwnKey.GroupNam: lambda dic: GROUP_PATH_SEPARATOR.join([dic[MukKey.KOD1], dic[MukKey.KOD2], dic[MukKey.KOD3]]),
    OwnKey.SrcIndex: lambda dic: '',
}
