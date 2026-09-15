from __future__ import annotations

from typing import Any, Mapping

from catlav.helpers import GROUP_PATH_SEPARATOR, _str

from .schema import SupplierKey


MUK_NO_MIN_ORDER_CATEGORY_LIST = {"Программное обеспечение"}
MUK_PLACEHOLDER_URL = "https://url"


def muk_part_name(dic: Mapping[Any, Any]) -> str:
    return _str(dic[SupplierKey.NAME])


def muk_on_the_way(dic: Mapping[Any, Any]) -> bool:
    """Treat either an expected or transit quantity as stock on the way."""
    return dic[SupplierKey.EXPECTED] != 0 or dic[SupplierKey.TRANSIT] != 0


def muk_no_min_order(dic: Mapping[Any, Any]) -> bool:
    """Apply MUK's minimum-order exemption to either category level."""
    return (
        dic[SupplierKey.KOD1] in MUK_NO_MIN_ORDER_CATEGORY_LIST
        or dic[SupplierKey.KOD2] in MUK_NO_MIN_ORDER_CATEGORY_LIST
    )


def muk_group_name(dic: Mapping[Any, Any]) -> str:
    return GROUP_PATH_SEPARATOR.join([dic[SupplierKey.KOD1], dic[SupplierKey.KOD2], dic[SupplierKey.KOD3]])


