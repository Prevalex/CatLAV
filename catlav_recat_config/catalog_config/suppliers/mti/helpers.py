from __future__ import annotations

import re
from typing import Any, Mapping

from catlav.utils import is_re_match_of_str

from .schema import SupplierKey


MTI_NOTEBOOK_SCREEN_PATTERN = re.compile(r"[\w\s]*ноутбук ([\d.]+)")
MTI_AMD_R_PATTERN = re.compile(r"(/R\d+ \d+)")
MTI_NOTEBOOK_CAT = 101
MTI_NO_MIN_ORDER_CATEGORY_LIST: set[int] = set()


def _mti_n(part_name: str) -> str:
    """Normalize MTI notebook names for the application's text search.

    The supplier writes a bare screen diagonal and separates AMD family/model
    with a space. The application adds a quote-marked diagonal token and joins
    AMD values such as ``R7 7735U`` into ``R7-7735U`` so equivalent products
    use the same search terms.
    """

    def _amdr(_match):
        return _match.group(1).replace(" ", "-")

    match = re.search(MTI_NOTEBOOK_SCREEN_PATTERN, part_name)
    match_flag = is_re_match_of_str(match)
    if match_flag:
        assert match is not None
        size = match.group(1).strip()
        if size:
            part_name = part_name.replace("ноутбук ", "ноутбук " + size + '" ')
        if "/R" in part_name:
            part_name = re.sub(MTI_AMD_R_PATTERN, _amdr, part_name)
    return part_name


def mti_avail_str(dic: Mapping[Any, Any]) -> str:
    """Append MTI's reserved quantity to its supplier availability text."""
    availability = dic[SupplierKey.store]
    reserved = dic[SupplierKey.reserved]
    if reserved > 0:
        availability += f"; R:{reserved}"
    return availability

