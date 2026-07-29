from __future__ import annotations

import argparse
import json
import keyword
import re
from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


DEFAULT_PRODUCT_LIST_KEY = "prod_list"
DEFAULT_ENCODING = "utf-8-sig"

CONVERTER_REFS = {
    "Any": "Any, None, xl_cell_type_gen",
    "str": "str, to_str, xl_cell_type_gen",
    "int": "int, to_int, xl_cell_type_int",
    "float": "float, to_float, xl_cell_type_float",
    "bool": "bool, to_bool, xl_cell_type_gen",
    "str_NoneType": "(str, NoneType), to_str_none, xl_cell_type_gen",
    "int_NoneType": "(int, NoneType), to_int_none, xl_cell_type_gen",
    "float_NoneType": "(float, NoneType), to_float_none, xl_cell_type_gen",
    "bool_NoneType": "(bool, NoneType), to_bool_none, xl_cell_type_gen",
}

BOOL_TRUE_VALUES = frozenset({"1", "Y", "YES", "TRUE", "T"})
BOOL_FALSE_VALUES = frozenset({"0", "N", "NO", "FALSE", "F"})


@dataclass(frozen=True)
class FieldInfo:
    source_key: str
    enum_name: str
    type_ref: str


def load_products(path: Path, product_list_key: str = DEFAULT_PRODUCT_LIST_KEY) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding=DEFAULT_ENCODING))

    if isinstance(data, list):
        products = data
    elif isinstance(data, dict):
        products = data.get(product_list_key)
    else:
        raise TypeError(f"{path}: expected JSON object or list, got {type(data).__name__}")

    if not isinstance(products, list):
        raise TypeError(f"{path}: expected list at key {product_list_key!r}")

    if not all(isinstance(item, dict) for item in products):
        raise TypeError(f"{path}: product list must contain dictionaries only")

    return products


def ordered_keys(rows: Iterable[dict[str, Any]]) -> list[str]:
    keys: OrderedDict[str, None] = OrderedDict()
    for row in rows:
        for key in row:
            keys.setdefault(key, None)
    return list(keys)


def normalize_enum_name(source_key: str) -> str:
    name = re.sub(r"\W+", "_", source_key.strip(), flags=re.ASCII).strip("_")
    if not name:
        name = "field"
    if name[0].isdigit():
        name = f"field_{name}"
    if keyword.iskeyword(name):
        name = f"{name}_"
    return name


def unique_enum_names(source_keys: Iterable[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    used: set[str] = set()

    for source_key in source_keys:
        base_name = normalize_enum_name(source_key)
        enum_name = base_name
        suffix = 2
        while enum_name in used:
            enum_name = f"{base_name}_{suffix}"
            suffix += 1
        used.add(enum_name)
        result[source_key] = enum_name

    return result


def normalize_tag(tag: str) -> str:
    parts = [part.lower() for part in re.split(r"\W+|_", tag.strip()) if part]
    normalized = "_".join(parts)

    if not normalized:
        raise ValueError("Supplier tag must not be empty")

    if normalized[0].isdigit():
        normalized = f"supplier_{normalized}"

    if keyword.iskeyword(normalized):
        normalized = f"{normalized}_"

    return normalized


def is_int_literal(value: str) -> bool:
    return bool(re.fullmatch(r"[+-]?\d+", value))


def is_float_literal(value: str) -> bool:
    return bool(re.fullmatch(r"[+-]?(?:\d+\.\d*|\d*\.\d+)", value))


def is_bool_literal(value: str) -> bool:
    return value.upper() in BOOL_TRUE_VALUES | BOOL_FALSE_VALUES


def infer_scalar_type(values: list[Any], source_key: str, bool_fields: set[str]) -> str:
    if not values:
        return "Any"

    value_types = {type(value) for value in values}

    if value_types <= {bool}:
        return "bool"

    # bool is a subclass of int, so mixed bool/numeric fields are intentionally left as Any.
    if bool in value_types:
        return "Any"

    if value_types <= {int}:
        return "int"

    if value_types <= {int, float}:
        return "float"

    if value_types <= {str}:
        strings = [value.strip() for value in values]

        if source_key in bool_fields and all(is_bool_literal(value) for value in strings):
            return "bool"

        if all(is_int_literal(value) for value in strings):
            return "int"

        if all(is_int_literal(value) or is_float_literal(value) for value in strings):
            return "float"

        return "str"

    return "Any"


def infer_field_type(
    rows: list[dict[str, Any]],
    source_key: str,
    bool_fields: set[str],
) -> str:
    values: list[Any] = []
    has_none = False

    for row in rows:
        if source_key not in row:
            has_none = True
            continue

        value = row[source_key]
        if value is None:
            has_none = True
            continue

        if isinstance(value, str) and value.strip() == "":
            has_none = True
            continue

        values.append(value)

    scalar_type = infer_scalar_type(values, source_key, bool_fields)

    if has_none and scalar_type != "Any":
        return f"{scalar_type}_NoneType"

    return scalar_type


def infer_fields(rows: list[dict[str, Any]], bool_fields: set[str] | None = None) -> list[FieldInfo]:
    if not rows:
        raise ValueError("Cannot infer schema from an empty product list")

    bool_fields = bool_fields or set()
    keys = ordered_keys(rows)
    enum_names = unique_enum_names(keys)

    return [
        FieldInfo(
            source_key=key,
            enum_name=enum_names[key],
            type_ref=infer_field_type(rows, key, bool_fields),
        )
        for key in keys
    ]


def render_schema(tag: str, fields: list[FieldInfo]) -> str:
    tag = normalize_tag(tag)
    key_class = "SupplierKey"
    fields_name = "SUPPLIER_FIELDS"
    descriptor_name = "supplier_descriptor"

    lines = [
        "from __future__ import annotations",
        "",
        "from enum import StrEnum",
        "from types import NoneType",
        "from typing import Any",
        "",
        "from catlav.converters import (",
        "    to_bool,",
        "    to_bool_none,",
        "    to_float,",
        "    to_float_none,",
        "    to_int,",
        "    to_int_none,",
        "    to_str,",
        "    to_str_none,",
        ")",
        "",
        "from catlav.schema import FieldSpec, ProductDescriptor",
        "",
        "from application.supplier_config.common import (",
        "    xl_cell_type_float,",
        "    xl_cell_type_gen,",
        "    xl_cell_type_int,",
        ")",
        "",
        "",
        f'SUPPLIER_NAME = "{tag}"',
        "",
        "",
        f"class {key_class}(StrEnum):",
    ]

    for field in fields:
        lines.append(f'    {field.enum_name} = "{field.source_key}"')

    lines.extend(["", "", f"{fields_name} = {{"])

    for field in fields:
        spec = CONVERTER_REFS[field.type_ref]
        lines.append(
            f"    {key_class}.{field.enum_name}: "
            f"FieldSpec({key_class}.{field.enum_name}, {spec}, \"\", False),"
        )

    lines.extend([
        "}",
        "",
        f"{descriptor_name} = ProductDescriptor({fields_name})",
        "",
    ])

    return "\n".join(lines)


def render_mapping() -> str:
    lines = [
        "from __future__ import annotations",
        "",
        "from application.supplier_config.common import OwnKey",
        "",
        "",
        "supplier_to_own = {",
    ]

    for own_key in [
        "SrcIndex",
        "Avail",
        "UahPrice",
        "PartNum",
        "Vendor",
        "PartName",
        "EAN",
        "UPC",
        "ShortUID",
        "OnStock",
        "OnTheWay",
        "Discount",
        "NetPrice",
        "NetIsUAH",
        "DistRate",
        "RrpPrice",
        "RrpIsUAH",
        "RrpCtrl",
        "WarrTerm",
        "WarrUnit",
        "NoMinOrd",
        "DistName",
        "DistCode",
        "WrHouse",
        "PartURL",
        "PictUrl",
        "GroupID",
        "GroupNam",
    ]:
        lines.append(f"    OwnKey.{own_key}: lambda dic: None,")

    lines.extend(["}", ""])
    return "\n".join(lines)


def render_transport() -> str:
    return "\n".join([
        "from __future__ import annotations",
        "",
        "from typing import TYPE_CHECKING",
        "",
        "from application.response_kinds import ResponseKind",
        "",
        "if TYPE_CHECKING:",
        "    from catlav import RequestRule",
        "",
        "",
        "REQUESTS: dict[str, RequestRule] = {",
        "    \"catalog\": {",
        "        \"response_kind\": ResponseKind.catalog,",
        "        \"source\": \"http\",",
        "        \"method\": \"GET\",",
        "        \"url\": \"\",",
        "        \"response_format\": \"json\",",
        "        \"required_variables\": (),",
        "        \"timeout\": 120,",
        "    },",
        "}",
        "",
    ])


def render_init(tag: str) -> str:
    tag = normalize_tag(tag)

    lines = [
        "from __future__ import annotations",
        "",
        "from application.response_kinds import ResponseKind",
        "",
        "from .mapping import supplier_to_own",
        "from .schema import SUPPLIER_FIELDS, SUPPLIER_NAME, SupplierKey, supplier_descriptor",
        "from .transport import REQUESTS",
        "",
        "",
        "supplier_config = {",
        "    \"name\": SUPPLIER_NAME,",
        "    \"error\": {},",
        "    \"parsers\": {",
        "        ResponseKind.catalog: {",
        "            \"kind\": \"items\",",
        "            \"path\": \"\",",
        "        },",
        "        ResponseKind.groups: {",
        "            \"kind\": \"groups\",",
        "            \"path\": \"\",",
        "            \"transform\": {},",
        "        },",
        "    },",
        "    \"mappings\": {",
        "        ResponseKind.catalog: {",
        "            \"source_descriptor\": supplier_descriptor,",
        "            \"mapping\": supplier_to_own,",
        "        },",
        "    },",
        "    \"requests\": REQUESTS,",
        "}",
        "",
        "__all__ = [",
        "    \"SUPPLIER_FIELDS\",",
        "    \"SupplierKey\",",
        "    \"SUPPLIER_NAME\",",
        "    \"supplier_config\",",
        "    \"supplier_descriptor\",",
        "    \"supplier_to_own\",",
        "]",
        "",
    ]

    return "\n".join(lines)


def write_package_file(path: Path, code: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"{path} already exists; pass --force to overwrite")
    path.write_text(code, encoding="utf-8", newline="\n")


def write_supplier_package(out_dir: Path, tag: str, schema_code: str, force: bool = False) -> Path:
    tag = normalize_tag(tag)
    supplier_dir = out_dir / tag
    supplier_dir.mkdir(parents=True, exist_ok=True)
    write_package_file(supplier_dir / "__init__.py", render_init(tag), force)
    write_package_file(supplier_dir / "schema.py", schema_code, force)
    write_package_file(supplier_dir / "mapping.py", render_mapping(), force)
    write_package_file(supplier_dir / "transport.py", render_transport(), force)
    return supplier_dir


def parse_bool_fields(value: str | None) -> set[str]:
    if not value:
        return set()
    return {item.strip() for item in value.split(",") if item.strip()}


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate a supplier config package from a product-list JSON file.",
    )
    parser.add_argument("--tag", required=True, help="Supplier tag, for example erc or mti.")
    parser.add_argument("--input", required=True, type=Path, help="JSON file with a product list.")
    parser.add_argument(
        "--out",
        type=Path,
        help="Base config folder. The supplier package is created as <out>/<tag>/.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Backward-compatible target schema.py file. Prefer --out for new suppliers.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files when using --out.",
    )
    parser.add_argument(
        "--product-list-key",
        default=DEFAULT_PRODUCT_LIST_KEY,
        help=f"Dictionary key containing products when input JSON is an object. Default: {DEFAULT_PRODUCT_LIST_KEY}.",
    )
    parser.add_argument(
        "--bool-fields",
        default="",
        help="Comma-separated source keys that may be inferred as bool from string values like 0/1 or Y/N.",
    )
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    if args.out is None and args.output is None:
        parser.error("one of --out or --output is required")

    products = load_products(args.input, args.product_list_key)
    tag = normalize_tag(args.tag)
    fields = infer_fields(products, parse_bool_fields(args.bool_fields))
    code = render_schema(tag, fields)

    if args.out is not None:
        supplier_dir = write_supplier_package(args.out, tag, code, args.force)
        print(f"Generated {supplier_dir} ({len(fields)} fields).")

    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(code, encoding="utf-8", newline="\n")
        print(f"Generated {args.output} ({len(fields)} fields).")


if __name__ == "__main__":
    main()
