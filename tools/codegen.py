from typing import Any
from pprint import pprint
from alib import (
    read_pydata_from_json_file,
    is_int_string,
    is_float_only_string,
    save_lines_to_file,
)
from types import NoneType
from pathlib import Path
import os

from alx.base import tag_inf

TYPE_REFS = {
    "str": "str, to_str, xl_cell_type_gen",
    "int": "int, to_int, xl_cell_type_int",
    "float": "float, to_float, xl_cell_type_float",
    "bool": "bool, to_bool, xl_cell_type_gen",
    "str_NoneType": "(str, NoneType), to_str_none, xl_cell_type_gen",
    "int_NoneType": "(int, NoneType), to_int_none, xl_cell_type_gen",
    "float_NoneType": "(float, NoneType), to_float_none, xl_cell_type_gen",
    "bool_NoneType": "(bool, NoneType), to_bool_none, xl_cell_type_gen",
}

###

BOOL_PAIRS = [
    ("0", "1"),
    ("Y", "N"),
    ("YES", "NO"),
]


def detect_column_types(rows: list[dict], bool_pairs=None) -> dict:
    if bool_pairs is None:
        bool_pairs = BOOL_PAIRS

    bool_pair_sets = [frozenset(item.upper() for item in pair) for pair in bool_pairs]

    all_keys = set()
    for row in rows:
        all_keys.update(row.keys())

    result = {}

    for key in all_keys:
        values = []
        has_none = False
        invalid = False

        for row in rows:
            if key not in row:
                continue

            value = row[key]

            if value is None:
                has_none = True
                continue

            if not isinstance(value, str):
                invalid = True
                break

            value = value.strip()

            if value == "":
                invalid = True
                break

            values.append(value)

        if invalid or not values:
            result[key] = None
            continue

        upper_values_set = frozenset(v.upper() for v in values)

        # 1. bool
        is_bool_like = any(upper_values_set <= pair_set for pair_set in bool_pair_sets)

        if is_bool_like:
            result[key] = [bool, NoneType] if has_none else [bool]
            continue

        # 2. int
        if all(is_int_string(v) for v in values):
            result[key] = [int, NoneType] if has_none else [int]
            continue

        # 3. float only
        if all(is_float_only_string(v) for v in values):
            result[key] = [float, NoneType] if has_none else [float]
            continue

        result[key] = None

    return result


###
def get_type_dict(dict_list: list[dict], guess_type: bool = True):
    type_dict: dict[str, Any] = {}

    # собираем типы значений
    for dic in dict_list:
        for key, typs in dic.items():
            typ = type(typs)
            if key not in type_dict:
                type_dict[key] = []
            if typ not in type_dict[key]:
                type_dict[key].append(typ)

    if guess_type:
        guess_dict = detect_column_types(dict_list, BOOL_PAIRS)
        for key, value in guess_dict.items():
            if value is not None:
                type_dict[key] = value

    # type_dict is ready
    for key, typs in type_dict.items():
        if len(typs) > 2:
            raise TypeError(f"Found more than 2 types for key {key}: {typs}")

        if len(typs) == 2:
            if NoneType not in typs:
                raise TypeError(f"Found no None type for key {key}: {typs}")
            else:
                has_none = True
                typs.remove(NoneType)
                typs = [typs[0], NoneType]
        ref = "_".join(t.__name__ for t in typs)

        type_dict[key] = ref

    return type_dict


# ErcKey.vendorId: FieldSpec(ErcKey.vendorId, str, to_str, xl_cell_type_text, "", False),


def gen_code(tag, type_dict: dict, type_refs: dict):
    tag_upper = tag.upper()
    tag_lower = tag.lower()
    code = [
f"""#!

from enum import StrEnum
from types import NoneType
from typing import Any

from supplier_config.common import FieldSpec, OwnKey, ProductDescriptor
from alib import (to_str, to_float, to_int, to_bool, to_str_none, to_float_none, to_int_none,
                  to_bool_none, xl_cell_type_gen, xl_cell_type_int, xl_cell_type_float,xl_cell_type_text)
                  
#from .{tag_lower}_aux import ...

TAG = "{tag_upper}"

class {tag}Key(StrEnum):"""]
    for key in type_dict:
        code.append(f'    {key} = "{key}"')

    code.append(f"\n{tag_upper}_FIELDS = {{ ")

    for key, value in type_dict.items():
        spec = type_refs.get(type_dict[key], "Any, None, xl_cell_type_gen")
        code.append(
            f'    {tag}Key.{key}: FieldSpec({tag}Key.{key}, {spec}, "", False),'
        )

    code.append("    }\n")
    code.append(f"{tag_lower}_descriptor = ProductDescriptor({tag_upper}_FIELDS)\n")
    code.append(f"{tag_lower}_to_own = {{}}")
    code.append(f"""
erc_config = {{
    "name": "{tag_upper}",
    "error": {{}},
    "cat": {{
        "kind": "",
        "path": "",
    }},
    "grp": {{
        "kind": "",
        "path": "",
        "transform": {{}},
    }},
    "source_descriptor": {tag_lower}_descriptor,
    "to_own": {tag_lower}_to_own,
}}
""")
    return code


if __name__ == "__main__":
    DATE = "2026-06-02"

    wrk_path = os.getenv(".WRK")
    if wrk_path is None:
        wrk_path = r"C:\aLX"

    tag_files = {
        "Asb": f"SRC_ASB_{DATE}.json",
        "Erc": f"SRC_ERC_{DATE}.json",
        "Mti": f"SRC_MTI_{DATE}.json",
        "Muk": f"SRC_MUK_{DATE}.json",
    }

    for tag in tag_files:
        cat_path = (
            Path(wrk_path)
            / Path(r"CodeWorks\Pycharm\Wrk\ReCat\.PyCat.Cat")
            / Path(tag_files[tag])
        )

        catalog: dict = read_pydata_from_json_file(cat_path)
        product_list: list[dict] = catalog["prod_list"]
        product: dict = product_list[0]

        stub = gen_code(tag, get_type_dict(product_list, guess_type=True), TYPE_REFS)

        stub_file = f"{tag.lower()}_stub.py"
        save_lines_to_file(stub, stub_file)
        print(f"File {stub_file}: saved.")
