from __future__ import annotations

import datetime
import hashlib
import re
import unicodedata
import urllib.parse
from collections.abc import Callable, Iterable, Mapping
from typing import Any

from .context import MappingContext, MappingFunction


SHORT_UID_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def curr_date_stamp() -> str:
    return datetime.datetime.now().date().isoformat()


def _normalize_uid_source(value: str) -> str:
    value = unicodedata.normalize("NFC", value).strip()
    return " ".join(value.split()).upper()


def _to_base36(value: int, length: int) -> str:
    if value == 0:
        return "0".rjust(length, "0")

    result = []
    while value > 0:
        value, remainder = divmod(value, 36)
        result.append(SHORT_UID_ALPHABET[remainder])
    return "".join(reversed(result)).rjust(length, "0")


def short_uid(value: str, length: int = 10) -> str:
    normalized = _normalize_uid_source(value)
    digest = hashlib.sha256(normalized.encode("utf-8")).digest()
    digest_int = int.from_bytes(digest, byteorder="big", signed=False)
    return _to_base36(digest_int % (36**length), length)


def safe_url(part: str) -> str:
    return urllib.parse.quote_plus(part)


def is_re_match_of_str(match_obj: re.Match[str] | None) -> bool:
    return match_obj is not None and all(
        isinstance(group, str) for group in match_obj.groups()
    )


def match_dict_by_key_value(list_of_dicts: list[dict[str, Any]], key_name: str, key_value: Any) -> int:
    return next(
        (index for index, item in enumerate(list_of_dicts) if item[key_name] == key_value),
        -1,
    )


def map_dic_to_dic(
    dic_in: Mapping[str, Any],
    map_tbl: Mapping[Any, MappingFunction],
    order: Iterable[Any] | None = None,
    *,
    context: MappingContext,
) -> dict[Any, Any]:
    """Evaluate target fields with one typed record and its operation's context."""
    keys = order if order is not None else map_tbl.keys()
    return {key: map_tbl[key](dic_in, context) for key in keys}


def apply_cvt_dict_to_dicts(
    dic_list: list[dict[str, Any]],
    cvt_dict: Mapping[str, Callable[[Any], Any] | None],
    *,
    default_key: str = "*",
) -> None:
    if not isinstance(dic_list, list):
        raise TypeError("dic_list must be a list")
    if not all(isinstance(row, dict) for row in dic_list):
        raise TypeError("dic_list must contain dictionaries only")
    if not all(callable(fun) or fun is None for fun in cvt_dict.values()):
        raise TypeError("cvt_dict values must be callable or None")

    for row in dic_list:
        for key, value in row.items():
            converter = cvt_dict.get(key, cvt_dict.get(default_key))
            if converter is not None:
                row[key] = converter(value)
