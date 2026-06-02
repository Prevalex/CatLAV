from __future__ import annotations

from typing import Any

from alib import match_dict_by_key_value, safe_url

from supplier_config.erc import ErcKey

ERC_NO_MIN_ORDER_CATEGORY_LIST = ["103.05.05.01", "103.05.05.02", "103.05.04.03"]
ERC_INT_DESC_URL_PATTERN = r"https://connect.erc.ua/dsk.aspx?w={}"


def erc_whs5(dic: dict[str, Any]) -> str:
    warehouses = dic[ErcKey.whs]
    index = match_dict_by_key_value(warehouses, "id", 5)
    if index == -1:
        raise ValueError(
            f'! (ERC) Не найден ключ "5" в словарях "whs" продукта '
            f"[{dic[ErcKey.code]}] {dic[ErcKey.gname]}"
        )
    return warehouses[index]["q"]


def erc_avail_str(dic: dict[str, Any]) -> str:
    availability = []
    for stock_dic in dic[ErcKey.whs]:
        if stock_dic["q"] != "0":
            availability.append(f"{stock_dic['id']}:{stock_dic['q']}")
    if int(dic[ErcKey.reserve]) > 0:
        availability.append(f"R:{dic[ErcKey.reserve]}")
    return ", ".join(availability)


def erc_on_stock(dic: dict[str, Any]) -> bool:
    return bool(dic[ErcKey.stock] or erc_whs5(dic) != "0")


def erc_warranty_unit(dic: dict[str, Any]) -> str:
    return {
        "1": "D",
        "2": "M",
        "3": "Y",
    }.get(dic[ErcKey.warrunit], "")


def erc_on_the_way(dic: dict[str, Any]) -> bool:
    return bool(
        dic[ErcKey.isTransitU] or dic[ErcKey.isTransitW] or dic[ErcKey.isTransitY]
    )


def erc_discount(dic: dict[str, Any]) -> bool:
    availability = erc_avail_str(dic)
    return (
        "44:" in availability
        or "55:" in availability
        or dic[ErcKey.vendor] == "!Розпродаж"
    )


def erc_part_url(dic: dict[str, Any]) -> str:
    return ERC_INT_DESC_URL_PATTERN.format(safe_url(dic[ErcKey.code].strip()))
