from dataclasses import dataclass
from pprint import pprint, pformat
from typing import Any
from catalog import (Entry, to_bool, to_float, to_int, to_str, xl_cell_type_text, xl_cell_type_int,
                     xl_cell_type_float, xl_cell_type_gen, ProductDescriptor, own)

from alib import match_dict_by_key_value, safe_url
from helpers import gen_part_uid, is_ean, is_upc, _str

ERC_NO_MIN_ORDER_CATEGORY_LIST = ["103.05.05.01", "103.05.05.02", "103.05.04.03", ]
ERC_INT_DESC_URL_PATTERN = r'https://connect.erc.ua/dsk.aspx?w={}'

@dataclass(frozen=True, slots=True)
class ERC(ProductDescriptor):
  vendorId:Entry = Entry('vendorId', str, to_str, xl_cell_type_text, '', False)           #: str   =>  '1321'
  vendor:Entry = Entry('vendor', str, to_str, xl_cell_type_text, '', False)             #: str   =>  'TRANSCEND'
  categoryId:Entry = Entry('categoryId', str, to_str, xl_cell_type_text, '', False)         #: str   =>  '106'
  category:Entry = Entry('category', str, to_str, xl_cell_type_text, '', False)           #: str   =>  "КОМП'ЮТЕРНІ КОМПОНЕНТИ, НАКОПИЧУВАЧІ"
  subCategoryId:Entry = Entry('subCategoryId', str, to_str, xl_cell_type_text, '', False)      #: str   =>  '106.01.01.07'
  subcategory:Entry = Entry('subcategory', str, to_str, xl_cell_type_text, '', False)        #: str   =>  "Пам'ять оперативна DDR ноутбуків"
  code:Entry = Entry('code', str, to_str, xl_cell_type_text, '', False)               #: str   =>  'JM2666HSE-16G'
  gname:Entry = Entry('gname', str, to_str, xl_cell_type_text, '', False)              #: str   =>  "Пам'ять ноутбука Transcend DDR4 16GB 2666"
  sprice:Entry = Entry('sprice',  float, to_float, xl_cell_type_float, '', False)       #: float =>  37.0
  promoRIC:Entry = Entry('promoRIC',  float, to_float, xl_cell_type_float, '', False)     #: float =>  0.0
  datefrom:Entry = Entry('datefrom',  Any, to_str, xl_cell_type_gen, '', False)           #: None|str => "2026-04-22T00:00:00",
  dateto:Entry = Entry('dateto',  Any, to_str, xl_cell_type_gen, '', False)             #: None|str => "2026-12-31T00:00:00",
  ddp:Entry = Entry('ddp', int, to_int, xl_cell_type_int,'', False)                  #: int   =>  0
  vat:Entry = Entry('vat',  float, to_float, xl_cell_type_float, '', False)          #: float =>  20.0
  pic:Entry = Entry('pic', str, to_str, xl_cell_type_text, '', False)                #: str   =>  'http://www.erc.ua/i/goods/JM2666HSE-16G.jpg'
  ean:Entry = Entry('ean', str, to_str, xl_cell_type_text, '', False)                #: str   =>  ''
  bar:Entry = Entry('bar', str, to_str, xl_cell_type_text, '', False)                #: str   =>  ''
  upc:Entry = Entry('upc', str, to_str, xl_cell_type_text, '', False)                #: str   =>  '760557847441'
  declar:Entry = Entry('declar',  Any, None, xl_cell_type_gen, '', False)                  #: any   =>  None
  tnvd:Entry = Entry('tnvd', str, to_str, xl_cell_type_text, '', False)               #: str   =>  '8473 30 20 00'
  cert:Entry = Entry('cert', Any, None, xl_cell_type_gen, '', False)                #: any   =>  None
  warr:Entry = Entry('warr', int, to_int, xl_cell_type_int,'', False)                 #: int   =>  60
  warrunit:Entry = Entry('warrunit', str, to_str, xl_cell_type_text, '', False)           #: str   =>  '2'
  addwarrN:Entry = Entry('addwarrN', Any, None, xl_cell_type_gen, '', False)              #: any   =>  None
  addwarrU:Entry = Entry('addwarrU', str, to_str, xl_cell_type_text, '', False)           #: str   =>  ''
  addwarrT:Entry = Entry('addwarrT', str, to_str, xl_cell_type_text, '', False)           #: str   =>  ''
  width:Entry = Entry('width', int, to_int, xl_cell_type_int,'', False)                   #: int   =>  100
  height:Entry = Entry('height', int, to_int, xl_cell_type_int,'', False)                  #: int   =>  10
  depth:Entry = Entry('depth', int, to_int, xl_cell_type_int,'', False)                   #: int   =>  130
  weight:Entry = Entry('weight',  float, to_float, xl_cell_type_float, '', False)          #: float =>  0.02
  volume:Entry = Entry('volume',  float, to_float, xl_cell_type_float, '', False)          #: float =>  0.00013
  RRP_UAH:Entry = Entry('RRP_UAH',  float, to_float, xl_cell_type_float, '', False)         #: float =>  1587.0
  monitor:Entry = Entry('monitor', bool, to_bool, xl_cell_type_gen, '', False)              #: bool  =>  False
  serialControl:Entry = Entry('serialControl', bool, to_bool, xl_cell_type_gen, '', False)        #: bool  =>  False
  isaction:Entry = Entry('isaction', int, to_int, xl_cell_type_int,'', False)                #: int   =>  0
  country:Entry = Entry('country', str, to_str, xl_cell_type_text, '', False)               #: str   =>  'Тайвань'
  whs:Entry = Entry('whs', list, None, xl_cell_type_text, '', False)                    #: list  =>  [{'id': 1, 'q': '11'}, {'id': 5, 'q': '0'},{'id': 44,'q': '0'}, {'id': 55, 'q': '0'}]
  stock:Entry = Entry('stock', bool, to_bool, xl_cell_type_gen, '', False)                #: bool  =>  True
  reserve:Entry = Entry('reserve', int, to_int, xl_cell_type_int,'', False)                 #: int   =>  0
  quantityinbox:Entry = Entry('quantityinbox', int, to_int, xl_cell_type_int,'', False)           #: int   =>  1
  isNewWare:Entry = Entry('isNewWare', bool, to_bool, xl_cell_type_gen, '', False)            #: bool  =>  False
  isAllreadyExistWare:Entry = Entry('isAllreadyExistWare', bool, to_bool, xl_cell_type_gen, '', False)  #: bool  =>  False
  isNotmakingWare:Entry = Entry('isNotmakingWare', bool, to_bool, xl_cell_type_gen, '', False)      #: bool  =>  False
  isTransitU:Entry = Entry('isTransitU', bool, to_bool, xl_cell_type_gen, '', False)           #: bool  =>  False
  isTransitW:Entry = Entry('isTransitW', bool, to_bool, xl_cell_type_gen, '', False)           #: bool  =>  False
  isTransitY:Entry = Entry('isTransitY', bool, to_bool, xl_cell_type_gen, '', False)           #: bool  =>  False
  actions:Entry = Entry('actions', str, to_str, xl_cell_type_text, '', False)               #: str   =>  ''
  isMarked:Entry = Entry('isMarked', bool, to_bool, xl_cell_type_gen, '', False)              #: bool  =>  False

erc = ERC()

def erc_whs5(dic):
    lst = dic[erc.whs.key]
    index = match_dict_by_key_value(lst, "id", 5)
    if index == -1:
        raise ValueError(
            f'! (ERC) Не найден ключ "5" в словарях "whs" продукта [{dic[erc.code]}] {erc.gname}'
        )
    return lst[index]["q"]


def erc_avail_str(dic):
    _erc_avail_lst = []
    for stock_dic in dic[erc.whs.key]:
        if stock_dic["q"] != "0":
            _erc_avail_lst.append(f"{stock_dic['id']}:{stock_dic['q']}")
    if int(dic[erc.reserve.key]) > 0:
        _erc_avail_lst.append(f"R:{dic[erc.reserve.key]}")
    return ", ".join(_erc_avail_lst)

ERC_dis_mark = 'ERC"'

erc_cvt = {
    own.DistName.key: lambda dic: ERC_dis_mark,
    own.DistCode.key: lambda dic: dic[erc.code.key].strip().upper(),
    own.ShortUID.key: lambda dic: gen_part_uid(dic[erc.code.key]),
    own.EAN.key: lambda dic: dic[erc.ean.key] if is_ean(dic[erc.ean.key]) else "",
    own.UPC.key: lambda dic: dic[erc.upc.key] if is_upc(dic[erc.upc.key]) else "",
    own.OnStock.key: lambda dic: (
        True if (dic[erc.stock.key] or (erc_whs5(dic) != "0")) else False
    ),
    own.PartNum.key: lambda dic: dic[erc.code.key].strip().upper(),
    # aca_part_pzm_id: lambda dic: '',
    own.PartName.key: lambda dic: _str(dic[erc.gname.key]),
    own.Vendor.key: lambda dic: dic[erc.vendor.key].strip(),  # .split(maxsplit=1)[0],
    own.NetPrice.key: lambda dic: dic[erc.sprice.key],
    own.UahPrice.key: lambda dic: None,  # заполняется позже
    own.NetIsUAH.key: lambda dic: False if (dic[erc.ddp.key] == 0) else True,
    own.RrpPrice.key: lambda dic: dic[erc.RRP_UAH.key],
    own.RrpIsUAH.key: lambda dic: True,
    own.RrpCtrl.key: lambda dic: dic[erc.monitor.key],
    own.WarrTerm.key: lambda dic: dic[erc.warr.key],
    own.WarrUnit.key: lambda dic: (
        "D"
        if dic[erc.warrunit.key] == "1"
        else "M"
        if dic[erc.warrunit.key] == "2"
        else "Y"
        if dic[erc.warrunit.key] == "3"
        else ""
    ),
    own.OnTheWay.key: lambda dic: (
        True
        if (
            dic[erc.isTransitU.key]
            or dic[erc.isTransitW.key]
            or dic[erc.isTransitY.key]
        )
        else False
    ),
    own.Discount.key: lambda dic: (
        True
        if (
            ("44:" in erc_avail_str(dic))
            or ("55:" in erc_avail_str(dic))
            or (dic[erc.vendor.key] == "!Розпродаж")
        )
        else False
    ),
    own.DistRate.key: lambda dic: 00.0000,
    own.NoMinOrd.key: lambda dic: (
        True
        if (dic[erc.subCategoryId.key] in ERC_NO_MIN_ORDER_CATEGORY_LIST)
        else False
    ),
    # aca_part_stock_id: lambda dic: 1 if dic[erc.stock] else (5 if (erc_whs5(dic) != '0') else 0),
    own.Avail.key: lambda dic: erc_avail_str(dic),
    own.WrHouse.key: lambda dic: "",
    own.PartURL.key: lambda dic: ERC_INT_DESC_URL_PATTERN.format(
        safe_url(dic[erc.code.key].strip())
    ),
    own.PictUrl.key: lambda dic: dic[erc.pic.key],
    own.GroupID.key: lambda dic: dic[erc.subCategoryId.key].split("."),
    own.GroupNam.key: lambda dic: dic[erc.subcategory.key],
    own.SrcIndex.key: lambda dic: "",
}

