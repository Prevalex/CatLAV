from __future__ import annotations

from typing import Any

from catlav.utils import match_dict_by_key_value, safe_url

from .schema import SupplierKey


ERC_NO_MIN_ORDER_CATEGORY_LIST = ["103.05.05.01", "103.05.05.02", "103.05.04.03"]
ERC_INT_DESC_URL_PATTERN = r"https://connect.erc.ua/dsk.aspx?w={}"


def erc_whs5(dic: dict[str, Any]) -> str:
    """Return quantity in ERC warehouse 5, which the stock rule requires.

    Raises:
        ValueError: If a catalog record does not contain warehouse 5.
    """
    warehouses = dic[SupplierKey.whs]
    index = match_dict_by_key_value(warehouses, "id", 5)
    if index > -1:
        return warehouses[index]["q"]
    else:
        index = match_dict_by_key_value(warehouses, "id", '5')
        if index > -1:
            return warehouses[index]["q"]
        else:
            return '0'


def erc_avail_str(dic: dict[str, Any]) -> str:
    """Build the application availability summary from non-empty warehouses and reserve."""
    availability = []
    for stock_dic in dic[SupplierKey.whs]:
        if stock_dic["q"] != "0":
            availability.append(f"{stock_dic['id']}:{stock_dic['q']}")
    if int(dic[SupplierKey.reserve]) > 0:
        availability.append(f"R:{dic[SupplierKey.reserve]}")
    return ", ".join(availability)


def erc_on_stock(dic: dict[str, Any]) -> bool:
    """Treat ERC's summary flag or a non-zero warehouse-5 quantity as stock."""
    return bool(dic[SupplierKey.stock] or erc_whs5(dic) != "0")


def erc_warranty_unit(dic: dict[str, Any]) -> str:
    """Translate ERC warranty-unit codes to day, month, or year markers."""
    return {
        "1": "D",
        "2": "M",
        "3": "Y",
    }.get(dic[SupplierKey.warrunit], "")


def erc_on_the_way(dic: dict[str, Any]) -> bool:
    """Combine the three ERC transit flags into one application flag."""
    return bool(
        dic[SupplierKey.isTransitU] or dic[SupplierKey.isTransitW] or dic[SupplierKey.isTransitY]
    )


def erc_discount(dic: dict[str, Any]) -> bool:
    """Recognize clearance warehouses 44/55 or ERC's clearance vendor marker."""
    availability = erc_avail_str(dic)
    return (
        "44:" in availability
        or "55:" in availability
        or dic[SupplierKey.vendor] == "!Розпродаж"
    )


def erc_part_url(dic: dict[str, Any]) -> str:
    return ERC_INT_DESC_URL_PATTERN.format(safe_url(dic[SupplierKey.code].strip()))

