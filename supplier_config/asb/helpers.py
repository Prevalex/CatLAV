from __future__ import annotations

import re
from typing import Any, Mapping

from helpers import _str

from .schema import AsbKey


ASB_NO_MIN_ORDER_CATEGORY_LIST: set[str] = set()
ASB_ON_STOCK = {"достаточно", "мало"}
ASB_LIFETIME_WARRANTY = 999999


def asb_part_name(dic: Mapping[Any, Any]) -> str:
    return re.sub(r'(")\(', r'\1 (', _str(dic[AsbKey.DESCRIPTION]))


def asb_on_stock(dic: Mapping[Any, Any]) -> bool:
    return dic[AsbKey.AVAIL].strip().lower() in ASB_ON_STOCK and bool(dic[AsbKey.MY_PRICE])


def asb_warranty_unit(dic: Mapping[Any, Any]) -> str:
    warranty_term = dic[AsbKey.WARRANTYTERM]
    if warranty_term is None:
        return ""
    if warranty_term == ASB_LIFETIME_WARRANTY:
        return "lifetime"
    return "M"


def asb_no_min_order(dic: Mapping[Any, Any]) -> bool:
    return dic[AsbKey.GROUP_NAME] in ASB_NO_MIN_ORDER_CATEGORY_LIST
