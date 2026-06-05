from __future__ import annotations

from typing import Any, Mapping

from helpers import GROUP_PATH_SEPARATOR, _str

from .schema import MukKey


MUK_NO_MIN_ORDER_CATEGORY_LIST = {"Программное обеспечение"}
MUK_PLACEHOLDER_URL = "https://url"


def muk_part_name(dic: Mapping[Any, Any]) -> str:
    return _str(dic[MukKey.NAME])


def muk_on_the_way(dic: Mapping[Any, Any]) -> bool:
    return dic[MukKey.EXPECTED] != 0 or dic[MukKey.TRANSIT] != 0


def muk_no_min_order(dic: Mapping[Any, Any]) -> bool:
    return (
        dic[MukKey.KOD1] in MUK_NO_MIN_ORDER_CATEGORY_LIST
        or dic[MukKey.KOD2] in MUK_NO_MIN_ORDER_CATEGORY_LIST
    )


def muk_group_name(dic: Mapping[Any, Any]) -> str:
    return GROUP_PATH_SEPARATOR.join([dic[MukKey.KOD1], dic[MukKey.KOD2], dic[MukKey.KOD3]])

