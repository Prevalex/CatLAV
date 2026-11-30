"""Generate application-owned CatLAV configuration scaffolds."""

from __future__ import annotations

import argparse
import importlib
import json
import keyword
import re
import sys
from collections import OrderedDict
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Iterable, Mapping


DEFAULT_PRODUCT_LIST_KEY = "prod_list"
DEFAULT_ENCODING = "utf-8-sig"
SUPPORTED_TYPE_REFS = frozenset({"Any", "str", "int", "float", "bool"})

FIELD_RENDERING = {
    "Any": ("Any", "None", "general"),
    "str": ("str", "to_str", "text"),
    "int": ("int", "to_int", "integer"),
    "float": ("float", "to_float", "number"),
    "bool": ("bool", "to_bool", "boolean"),
    "str_NoneType": ("(str, NoneType)", "to_str_none", "text"),
    "int_NoneType": ("(int, NoneType)", "to_int_none", "integer"),
    "float_NoneType": ("(float, NoneType)", "to_float_none", "number"),
    "bool_NoneType": ("(bool, NoneType)", "to_bool_none", "boolean"),
}

BOOL_TRUE_VALUES = frozenset({"1", "Y", "YES", "TRUE", "T"})
BOOL_FALSE_VALUES = frozenset({"0", "N", "NO", "FALSE", "F"})

TYPE_REVIEW_COMMENT = "TODO: inferred type; verify against the data contract."
MAPPING_REVIEW_COMMENT = (
    "TODO: inferred mapping; verify against the business rules."
)
MAPPING_REQUIRED_COMMENT = "TODO: mapping requires implementation."


@dataclass(frozen=True)
class CatalogSample:
    """Represent one JSON catalog and the product-list location inside it."""

    header: Mapping[str, Any]
    products: list[dict[str, Any]]
    product_list_key: str
    root_is_list: bool


@dataclass(frozen=True)
class FieldInfo:
    source_key: str
    enum_name: str
    type_ref: str
    optional: bool


@dataclass(frozen=True)
class MappingGuess:
    own_key: str
    source_key: str | None


def load_catalog(
    path: Path,
    product_list_key: str = DEFAULT_PRODUCT_LIST_KEY,
) -> CatalogSample:
    """Load one JSON catalog whose products are a root list or named list."""
    data = json.loads(path.read_text(encoding=DEFAULT_ENCODING))
    products: Any

    if isinstance(data, list):
        products = data
        header: Mapping[str, Any] = {}
        root_is_list = True
    elif isinstance(data, dict):
        products = data.get(product_list_key)
        header = {
            key: value
            for key, value in data.items()
            if key != product_list_key
        }
        root_is_list = False
    else:
        raise TypeError(
            f"{path}: expected JSON object or list, got {type(data).__name__}"
        )

    if not isinstance(products, list):
        raise TypeError(f"{path}: expected list at key {product_list_key!r}")
    if not all(isinstance(item, dict) for item in products):
        raise TypeError(f"{path}: product list must contain dictionaries only")

    return CatalogSample(
        header=header,
        products=products,
        product_list_key=product_list_key,
        root_is_list=root_is_list,
    )


def load_products(
    path: Path,
    product_list_key: str = DEFAULT_PRODUCT_LIST_KEY,
) -> list[dict[str, Any]]:
    """Load only product dictionaries from a catalog sample."""
    return load_catalog(path, product_list_key).products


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
        raise ValueError("Supplier name must not be empty")
    if normalized[0].isdigit():
        normalized = f"supplier_{normalized}"
    if keyword.iskeyword(normalized):
        normalized = f"{normalized}_"

    return normalized


def validate_module_name(value: str) -> str:
    parts = value.split(".")
    if not parts or any(not part.isidentifier() or keyword.iskeyword(part) for part in parts):
        raise ValueError(f"Invalid Python module name: {value!r}")
    return value


def resolve_vocabulary_module(
    own_module: str,
    explicit_module: str | None,
    module_name: str,
) -> str:
    """Return an explicit vocabulary module or infer its own-package sibling."""
    own_module = validate_module_name(own_module)
    if explicit_module is not None:
        return validate_module_name(explicit_module)

    package_name, separator, _ = own_module.rpartition(".")
    if not separator:
        raise ValueError(
            f"Cannot infer {module_name!r} next to top-level own module "
            f"{own_module!r}; pass its module explicitly."
        )
    return f"{package_name}.{module_name}"


def validate_vocabulary_member(value: str, label: str) -> str:
    """Validate a canonical lowercase name emitted as a StrEnum member access."""
    normalized = value.strip().lower()
    if value != normalized or not normalized:
        raise ValueError(
            f"{label} {value!r} must use non-empty canonical lowercase"
        )
    if not normalized.isidentifier() or keyword.iskeyword(normalized):
        raise ValueError(
            f"{label} {value!r} must be a valid lowercase Python identifier"
        )
    return normalized


def load_own_fields(own_module: str) -> list[FieldInfo]:
    """Import an application own module and return its canonical OwnKey fields."""
    own_module = validate_module_name(own_module)
    working_directory = str(Path.cwd())
    added_working_directory = working_directory not in sys.path
    if added_working_directory:
        sys.path.insert(0, working_directory)
    try:
        try:
            module = importlib.import_module(own_module)
        except ImportError as exc:
            raise ValueError(
                f"Cannot import own module {own_module!r}: {exc}"
            ) from exc
    finally:
        if added_working_directory:
            sys.path.remove(working_directory)

    own_key = getattr(module, "OwnKey", None)
    if (
        not isinstance(own_key, type)
        or not issubclass(own_key, str)
        or not issubclass(own_key, Enum)
    ):
        raise ValueError(
            f"Own module {own_module!r} must export a StrEnum-compatible OwnKey"
        )

    members = list(own_key)
    if not members:
        raise ValueError(f"OwnKey from {own_module!r} must declare at least one field")
    if len(own_key.__members__) != len(members):
        raise ValueError(f"OwnKey from {own_module!r} must not contain aliases")

    fields: list[FieldInfo] = []
    for member in members:
        value = member.value
        if not isinstance(value, str) or not value:
            raise ValueError(
                f"OwnKey.{member.name} from {own_module!r} must have a non-empty "
                "string value"
            )
        fields.append(
            FieldInfo(
                source_key=value,
                enum_name=member.name,
                type_ref="Any",
                optional=False,
            )
        )
    return fields


def validate_pairing_options(
    *,
    own_input: Path | None,
    own_product_list_key: str | None,
    join: str | None,
) -> None:
    """Require paired-catalog options to be used together with ``--join``."""
    if join is not None and own_input is None:
        raise ValueError("--join requires --own-input")
    if join is None and own_input is not None:
        raise ValueError("--own-input is only used with --join")
    if own_product_list_key is not None and own_input is None:
        raise ValueError("--own-product-list-key requires --join and --own-input")


def is_bool_literal(value: str) -> bool:
    return value.upper() in BOOL_TRUE_VALUES | BOOL_FALSE_VALUES


def infer_scalar_type(
    values: list[Any],
    source_key: str,
    bool_fields: set[str],
) -> str:
    """Infer conservatively, preserving JSON strings unless explicitly boolean."""
    if not values:
        return "Any"

    value_types = {type(value) for value in values}
    if value_types <= {bool}:
        return "bool"
    # bool is a subclass of int; mixed bool/numeric values are ambiguous.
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
        return "str"
    return "Any"


def infer_field_type(
    rows: list[dict[str, Any]],
    source_key: str,
    bool_fields: set[str],
    type_overrides: Mapping[str, str],
) -> tuple[str, bool]:
    values: list[Any] = []
    optional = False

    for row in rows:
        if source_key not in row or row[source_key] is None:
            optional = True
            continue
        values.append(row[source_key])

    scalar_type = type_overrides.get(
        source_key,
        infer_scalar_type(values, source_key, bool_fields),
    )
    if optional and scalar_type != "Any":
        return f"{scalar_type}_NoneType", True
    return scalar_type, optional


def infer_fields(
    rows: list[dict[str, Any]],
    bool_fields: set[str] | None = None,
    type_overrides: Mapping[str, str] | None = None,
) -> list[FieldInfo]:
    if not rows:
        raise ValueError("Cannot infer schema from an empty product list")

    bool_fields = bool_fields or set()
    type_overrides = type_overrides or {}
    unknown_overrides = sorted(set(type_overrides) - set(ordered_keys(rows)))
    if unknown_overrides:
        raise ValueError(
            "Type overrides reference unknown fields: "
            + ", ".join(unknown_overrides)
        )

    keys = ordered_keys(rows)
    enum_names = unique_enum_names(keys)
    result: list[FieldInfo] = []
    for key in keys:
        type_ref, optional = infer_field_type(
            rows,
            key,
            bool_fields,
            type_overrides,
        )
        result.append(
            FieldInfo(
                source_key=key,
                enum_name=enum_names[key],
                type_ref=type_ref,
                optional=optional,
            )
        )
    return result


def _render_field_specs(
    key_class: str,
    fields_name: str,
    fields: list[FieldInfo],
    *,
    source_converters: bool,
) -> list[str]:
    lines = [f"{fields_name} = {{"]
    for field in fields:
        type_expression, converter, fmt = FIELD_RENDERING[field.type_ref]
        if not source_converters:
            converter = "None"
        key = f"{key_class}.{field.enum_name}"
        lines.extend(
            [
                f"    {key}: FieldSpec(",
                f"        {key},",
                f"        {type_expression},  # {TYPE_REVIEW_COMMENT}",
                f"        {converter},",
                f'        "{fmt}",',
                '        "",',
                f"        {field.optional},",
                "    ),",
            ]
        )
    lines.append("}")
    return lines


def _render_type_imports(fields: list[FieldInfo]) -> list[str]:
    lines: list[str] = []
    if any(field.type_ref.endswith("_NoneType") for field in fields):
        lines.append("from types import NoneType")
    if any(field.type_ref == "Any" for field in fields):
        lines.append("from typing import Any")
    return lines


def render_schema(tag: str, fields: list[FieldInfo]) -> str:
    tag = normalize_tag(tag)
    lines = [
        "from __future__ import annotations",
        "",
        "from enum import StrEnum",
    ]
    lines.extend(_render_type_imports(fields))
    lines.extend(["", "from catlav import FieldSpec, ProductDescriptor"])

    converters = sorted({
        FIELD_RENDERING[field.type_ref][1]
        for field in fields
        if FIELD_RENDERING[field.type_ref][1] != "None"
    })
    if len(converters) == 1:
        lines.append(f"from catlav.converters import {converters[0]}")
    elif converters:
        lines.append("from catlav.converters import (")
        lines.extend(f"    {converter}," for converter in converters)
        lines.append(")")

    lines.extend(
        [
            "",
            "",
            f'SUPPLIER_NAME = "{tag}"',
            "",
            "",
            "class SupplierKey(StrEnum):",
        ]
    )
    lines.extend(
        f'    {field.enum_name} = {field.source_key!r}'
        for field in fields
    )
    lines.extend(["", ""])
    lines.extend(
        _render_field_specs(
            "SupplierKey",
            "SUPPLIER_FIELDS",
            fields,
            source_converters=True,
        )
    )
    lines.extend(
        [
            "",
            "supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)",
            "",
            "__all__ = [",
            '    "SUPPLIER_FIELDS",',
            '    "SUPPLIER_NAME",',
            '    "SupplierKey",',
            '    "supplier_descriptor",',
            "]",
            "",
        ]
    )
    return "\n".join(lines)


def render_own(fields: list[FieldInfo]) -> str:
    lines = [
        "from __future__ import annotations",
        "",
        "from enum import StrEnum",
    ]
    lines.extend(_render_type_imports(fields))
    lines.extend(
        [
            "",
            "from catlav import FieldSpec, ProductDescriptor",
            "",
            "",
            "class OwnKey(StrEnum):",
        ]
    )
    lines.extend(
        f'    {field.enum_name} = {field.source_key!r}'
        for field in fields
    )
    lines.extend(["", ""])
    lines.extend(
        _render_field_specs(
            "OwnKey",
            "OWN_FIELDS",
            fields,
            source_converters=False,
        )
    )
    lines.extend(
        [
            "",
            "own_descriptor = ProductDescriptor(OWN_FIELDS)",
            "",
            "__all__ = [\"OWN_FIELDS\", \"OwnKey\", \"own_descriptor\"]",
            "",
        ]
    )
    return "\n".join(lines)


def parse_join(value: str) -> tuple[str, str]:
    source_key, separator, own_key = value.partition("=")
    source_key = source_key.strip()
    own_key = own_key.strip()
    if not separator or not source_key or not own_key or "=" in own_key:
        raise ValueError("Join must have the form SOURCE_FIELD=OWN_FIELD")
    return source_key, own_key


def _join_value(value: Any) -> tuple[str, Any]:
    if value is None or value == "":
        raise ValueError("Join fields must not contain empty values")
    if isinstance(value, str):
        return "str", value.strip().casefold()
    return type(value).__name__, value


def pair_products(
    source_rows: list[dict[str, Any]],
    own_rows: list[dict[str, Any]],
    join: tuple[str, str],
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    source_key, own_key = join
    if any(source_key not in row for row in source_rows):
        raise ValueError(f"Source join field {source_key!r} is missing in some products")
    if any(own_key not in row for row in own_rows):
        raise ValueError(f"Own join field {own_key!r} is missing in some products")

    source_index: dict[tuple[str, Any], dict[str, Any]] = {}
    for row in source_rows:
        value = _join_value(row[source_key])
        if value in source_index:
            raise ValueError(f"Source join field {source_key!r} is not unique")
        source_index[value] = row

    seen_own: set[tuple[str, Any]] = set()
    pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    unmatched = 0
    for row in own_rows:
        value = _join_value(row[own_key])
        if value in seen_own:
            raise ValueError(f"Own join field {own_key!r} is not unique")
        seen_own.add(value)
        source = source_index.get(value)
        if source is None:
            unmatched += 1
            continue
        pairs.append((source, row))

    if unmatched:
        raise ValueError(
            f"{unmatched} own product(s) do not match source join field {source_key!r}"
        )
    if not pairs:
        raise ValueError("Join produced no product pairs")
    return pairs


def _same_typed_value(left: Any, right: Any) -> bool:
    return type(left) is type(right) and left == right


def infer_mapping_guesses(
    pairs: list[tuple[dict[str, Any], dict[str, Any]]],
    source_fields: list[FieldInfo],
    own_fields: list[FieldInfo],
) -> list[MappingGuess]:
    guesses: list[MappingGuess] = []
    for own_field in own_fields:
        candidates = []
        for source_field in source_fields:
            if all(
                source_field.source_key in source
                and own_field.source_key in own
                and _same_typed_value(
                    source[source_field.source_key],
                    own[own_field.source_key],
                )
                for source, own in pairs
            ):
                candidates.append(source_field.source_key)
        guesses.append(
            MappingGuess(
                own_key=own_field.source_key,
                source_key=candidates[0] if len(candidates) == 1 else None,
            )
        )
    return guesses


def render_mapping(
    source_fields: list[FieldInfo],
    own_fields: list[FieldInfo],
    guesses: list[MappingGuess],
    own_module: str,
) -> str:
    own_module = validate_module_name(own_module)
    source_enum_names = {
        field.source_key: field.enum_name
        for field in source_fields
    }
    own_enum_names = {
        field.source_key: field.enum_name
        for field in own_fields
    }

    lines = [
        "from __future__ import annotations",
        "",
        f"from {own_module} import OwnKey",
        "",
        "from .schema import SupplierKey",
        "",
        "",
        "def _mapping_required(field_name: str):",
        "    raise NotImplementedError(f\"Mapping for {field_name!r} must be implemented\")",
        "",
        "",
        "# context contains reference data prepared by the caller; mapping performs no I/O.",
        "supplier_to_own = {",
    ]
    for guess in guesses:
        own_enum = own_enum_names[guess.own_key]
        if guess.source_key is not None:
            source_enum = source_enum_names[guess.source_key]
            lines.extend(
                [
                    f"    # {MAPPING_REVIEW_COMMENT}",
                    f"    OwnKey.{own_enum}: (",
                    f"        lambda record, context: record[SupplierKey.{source_enum}]",
                    "    ),",
                ]
            )
        else:
            lines.extend(
                [
                    f"    # {MAPPING_REQUIRED_COMMENT}",
                    f"    OwnKey.{own_enum}: (",
                    f'        lambda record, context: _mapping_required({guess.own_key!r})',
                    "    ),",
                ]
            )
    lines.extend(["}", ""])
    return "\n".join(lines)


def render_transport(
    tag: str,
    *,
    request_ids_module: str,
    response_kinds_module: str,
    response_kind: str = "catalog",
    request_id: str = "catalog",
) -> str:
    tag = normalize_tag(tag)
    request_ids_module = validate_module_name(request_ids_module)
    response_kinds_module = validate_module_name(response_kinds_module)
    response_kind = validate_vocabulary_member(response_kind, "Response kind")
    request_id = validate_vocabulary_member(request_id, "Request ID")
    file_variable = f"{tag}_catalog_file"
    return "\n".join(
        [
            "from __future__ import annotations",
            "",
            "from typing import TYPE_CHECKING",
            "",
            f"from {request_ids_module} import RequestId",
            f"from {response_kinds_module} import ResponseKind",
            "",
            "if TYPE_CHECKING:",
            "    from catlav import RequestRule",
            "",
            "",
            "REQUESTS: dict[RequestId, RequestRule] = {",
            f"    RequestId.{request_id}: {{",
            f"        \"response_kind\": ResponseKind.{response_kind},",
            '        "source": "file",',
            f'        "path": "{{{file_variable}}}",',
            '        "response_format": "json",',
            f'        "required_variables": ({file_variable!r},),',
            "    },",
            "}",
            "",
        ]
    )


def product_jsonpath(sample: CatalogSample) -> str:
    if sample.root_is_list:
        return "$[*]"
    return f"$[{json.dumps(sample.product_list_key)}][*]"


def render_init(
    tag: str,
    *,
    response_kinds_module: str,
    response_kind: str = "catalog",
    parser_path: str = f'$["{DEFAULT_PRODUCT_LIST_KEY}"][*]',
) -> str:
    normalize_tag(tag)
    response_kinds_module = validate_module_name(response_kinds_module)
    response_kind = validate_vocabulary_member(response_kind, "Response kind")
    lines = [
        "from __future__ import annotations",
        "",
        f"from {response_kinds_module} import ResponseKind",
        "",
        "from .mapping import supplier_to_own",
        "from .schema import (",
        "    SUPPLIER_FIELDS,",
        "    SUPPLIER_NAME,",
        "    SupplierKey,",
        "    supplier_descriptor,",
        ")",
        "from .transport import REQUESTS",
        "",
        "",
        "supplier_config = {",
        '    "name": SUPPLIER_NAME,',
        '    "parsers": {',
        f"        ResponseKind.{response_kind}: {{",
        '            "kind": "items",',
        f'            "path": {parser_path!r},',
        "        },",
        "    },",
        '    "mappings": {',
        f"        ResponseKind.{response_kind}: {{",
        '            "source_descriptor": supplier_descriptor,',
        '            "mapping": supplier_to_own,',
        "        },",
        "    },",
        '    "requests": REQUESTS,',
        "}",
        "",
        "__all__ = [",
        '    "SUPPLIER_FIELDS",',
        '    "SUPPLIER_NAME",',
        '    "SupplierKey",',
        '    "supplier_config",',
        '    "supplier_descriptor",',
        '    "supplier_to_own",',
        "]",
        "",
    ]
    return "\n".join(lines)


def write_generated_file(path: Path, code: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"{path} already exists; pass --force to overwrite")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf-8", newline="\n")


def write_supplier_package(
    out_dir: Path,
    tag: str,
    *,
    schema_code: str,
    mapping_code: str,
    transport_code: str,
    init_code: str,
    force: bool = False,
) -> Path:
    tag = normalize_tag(tag)
    supplier_dir = out_dir / tag
    generated = {
        supplier_dir / "__init__.py": init_code,
        supplier_dir / "schema.py": schema_code,
        supplier_dir / "mapping.py": mapping_code,
        supplier_dir / "transport.py": transport_code,
    }
    if not force:
        existing = [path for path in generated if path.exists()]
        if existing:
            raise FileExistsError(
                f"{existing[0]} already exists; pass --force to overwrite"
            )
    supplier_dir.mkdir(parents=True, exist_ok=True)
    for path, code in generated.items():
        write_generated_file(path, code, force)
    return supplier_dir


def parse_bool_fields(value: str | None) -> set[str]:
    if not value:
        return set()
    return {item.strip() for item in value.split(",") if item.strip()}


def parse_type_overrides(values: Iterable[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for value in values:
        field, separator, type_ref = value.partition("=")
        field = field.strip()
        type_ref = type_ref.strip()
        if not separator or not field or type_ref not in SUPPORTED_TYPE_REFS:
            supported = ", ".join(sorted(SUPPORTED_TYPE_REFS))
            raise ValueError(
                f"Field type must have the form FIELD=TYPE; supported: {supported}"
            )
        if field in result:
            raise ValueError(f"Type override for {field!r} is repeated")
        result[field] = type_ref
    return result


def _add_sample_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--input", required=True, type=Path, help="JSON catalog sample.")
    parser.add_argument(
        "--product-list-key",
        default=DEFAULT_PRODUCT_LIST_KEY,
        help=(
            "Dictionary key containing products when input JSON is an object. "
            f"Default: {DEFAULT_PRODUCT_LIST_KEY}."
        ),
    )
    parser.add_argument(
        "--bool-fields",
        default="",
        help=(
            "Comma-separated string fields that may be inferred as bool from "
            "values such as 0/1 or Y/N."
        ),
    )
    parser.add_argument(
        "--field-type",
        action="append",
        default=[],
        metavar="FIELD=TYPE",
        help=(
            "Override one inferred field type. Repeat as needed; supported "
            "types: Any, str, int, float, bool."
        ),
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="catlav-scaffold",
        description="Generate application-owned CatLAV configuration scaffolds.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    own_parser = commands.add_parser(
        "own",
        help="Generate an application own-catalog descriptor module.",
    )
    _add_sample_arguments(own_parser)
    own_parser.add_argument(
        "--out",
        required=True,
        type=Path,
        help="Target own schema module; convention: catalog_config/schema.py.",
    )
    own_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite the target file if it already exists.",
    )

    supplier_parser = commands.add_parser(
        "supplier",
        help="Generate one supplier configuration package.",
    )
    _add_sample_arguments(supplier_parser)
    supplier_parser.add_argument(
        "--name",
        dest="supplier_name",
        required=True,
        metavar="SUPPLIER_NAME",
        help="Supplier name used to derive the package name.",
    )
    supplier_parser.add_argument(
        "--own-input",
        type=Path,
        help=(
            "Paired JSON catalog in the application own format. Optional and "
            "used only with --join to infer direct mappings."
        ),
    )
    supplier_parser.add_argument(
        "--own-product-list-key",
        help=(
            "Product-list key inside --own-input. Used only with --join; "
            f"default in that mode: {DEFAULT_PRODUCT_LIST_KEY}."
        ),
    )
    supplier_parser.add_argument(
        "--join",
        help=(
            "Optional paired mapping inference in SOURCE_FIELD=OWN_FIELD form. "
            "Requires --own-input; without it, mappings are OwnKey-based TODOs."
        ),
    )
    supplier_parser.add_argument(
        "--own-module",
        required=True,
        help=(
            "Importable dotted Python module exporting OwnKey; its members "
            "define generated mapping targets. For example "
            "catalog_app.catalog_config.schema."
        ),
    )
    supplier_parser.add_argument(
        "--request-ids-module",
        help=(
            "Dotted module exporting RequestId. By default, infer request_ids "
            "next to --own-module."
        ),
    )
    supplier_parser.add_argument(
        "--response-kinds-module",
        help=(
            "Dotted module exporting ResponseKind. By default, infer "
            "response_kinds next to --own-module."
        ),
    )
    supplier_parser.add_argument(
        "--response-kind",
        default="catalog",
        help="ResponseKind member for the generated request. Default: catalog.",
    )
    supplier_parser.add_argument(
        "--request-id",
        default="catalog",
        help="RequestId member for the generated file request. Default: catalog.",
    )
    supplier_parser.add_argument(
        "--out",
        required=True,
        type=Path,
        help=(
            "Base suppliers folder; convention: catalog_config/suppliers. "
            "The normalized package is created as <out>/<supplier_name>/."
        ),
    )
    supplier_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing generated supplier files.",
    )
    return parser


def _run_own(args: argparse.Namespace) -> None:
    sample = load_catalog(args.input, args.product_list_key)
    fields = infer_fields(
        sample.products,
        parse_bool_fields(args.bool_fields),
        parse_type_overrides(args.field_type),
    )
    write_generated_file(args.out, render_own(fields), args.force)
    print(f"Generated {args.out} ({len(fields)} own fields; all inferred types require review).")


def _run_supplier(args: argparse.Namespace) -> None:
    validate_pairing_options(
        own_input=args.own_input,
        own_product_list_key=args.own_product_list_key,
        join=args.join,
    )
    request_ids_module = resolve_vocabulary_module(
        args.own_module,
        args.request_ids_module,
        "request_ids",
    )
    response_kinds_module = resolve_vocabulary_module(
        args.own_module,
        args.response_kinds_module,
        "response_kinds",
    )
    source_sample = load_catalog(args.input, args.product_list_key)
    source_fields = infer_fields(
        source_sample.products,
        parse_bool_fields(args.bool_fields),
        parse_type_overrides(args.field_type),
    )
    own_fields = load_own_fields(args.own_module)

    if args.join:
        assert args.own_input is not None
        own_sample = load_catalog(
            args.own_input,
            args.own_product_list_key or DEFAULT_PRODUCT_LIST_KEY,
        )
        pairs = pair_products(
            source_sample.products,
            own_sample.products,
            parse_join(args.join),
        )
        guesses = infer_mapping_guesses(pairs, source_fields, own_fields)
    else:
        pairs = []
        guesses = [MappingGuess(field.source_key, None) for field in own_fields]

    supplier_dir = write_supplier_package(
        args.out,
        args.supplier_name,
        schema_code=render_schema(args.supplier_name, source_fields),
        mapping_code=render_mapping(
            source_fields,
            own_fields,
            guesses,
            args.own_module,
        ),
        transport_code=render_transport(
            args.supplier_name,
            request_ids_module=request_ids_module,
            response_kinds_module=response_kinds_module,
            response_kind=args.response_kind,
            request_id=args.request_id,
        ),
        init_code=render_init(
            args.supplier_name,
            response_kinds_module=response_kinds_module,
            response_kind=args.response_kind,
            parser_path=product_jsonpath(source_sample),
        ),
        force=args.force,
    )
    inferred = sum(guess.source_key is not None for guess in guesses)
    pair_summary = f" from {len(pairs)} paired products" if pairs else ""
    print(
        f"Generated {supplier_dir} ({len(source_fields)} source fields, "
        f"{inferred}/{len(guesses)} mapping guesses{pair_summary}; "
        "all guesses require review)."
    )


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()
    try:
        if args.command == "own":
            _run_own(args)
        else:
            _run_supplier(args)
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
