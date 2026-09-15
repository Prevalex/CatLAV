from __future__ import annotations

import re
from typing import Any, Mapping

from catlav.helpers import _str

from .schema import SupplierKey


ASB_NO_MIN_ORDER_CATEGORY_LIST: set[str] = set()
ASB_ON_STOCK = {"достаточно", "мало"}
ASB_LIFETIME_WARRANTY = 999999


def asb_part_name(dic: Mapping[Any, Any]) -> str:
    """Normalize ASB text and preserve a space before quoted parentheses."""
    return re.sub(r'(")\(', r'\1 (', _str(dic[SupplierKey.DESCRIPTION]))


def asb_on_stock(dic: Mapping[Any, Any]) -> bool:
    """Require both an available ASB status and a non-zero supplier price."""
    return dic[SupplierKey.AVAIL].strip().lower() in ASB_ON_STOCK and bool(dic[SupplierKey.MY_PRICE])


def asb_warranty_unit(dic: Mapping[Any, Any]) -> str:
    """Map ASB's lifetime sentinel to ``lifetime`` and regular terms to months."""
    warranty_term = dic[SupplierKey.WARRANTYTERM]
    if warranty_term is None:
        return ""
    if warranty_term == ASB_LIFETIME_WARRANTY:
        return "lifetime"
    return "M"


def asb_no_min_order(dic: Mapping[Any, Any]) -> bool:
    """Return whether the product category is exempt from ASB's minimum order."""
    return dic[SupplierKey.GROUP_NAME] in ASB_NO_MIN_ORDER_CATEGORY_LIST

