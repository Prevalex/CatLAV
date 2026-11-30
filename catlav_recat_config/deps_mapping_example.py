"""Offline DEPS example: resolve only Vendor, GroupID and GroupNam using context.

This is a runnable reference-data example, not the complete DEPS own mapping.
Other mandatory field mappings remain the supplier author's responsibility.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from catlav import MappingContext, map_records, parse_response, validate_response

from .catalog_config.response_kinds import ResponseKind
from .catalog_config.schema import OwnKey
from .catalog_config.suppliers.deps import supplier_config, supplier_to_own
from .catalog_config.suppliers.deps.schema import supplier_descriptor


SAMPLES = Path(__file__).with_name("samples")
REFERENCE_FIELDS = (OwnKey.Vendor, OwnKey.GroupID, OwnKey.GroupNam)


def _sample(name: str) -> Any:
    return json.loads((SAMPLES / f"deps.{name}.in.json").read_text(encoding="utf-8"))


def load_reference_context() -> MappingContext:
    """Prepare reference dictionaries from saved DEPS samples without HTTP.

    Vendor/category keys and path IDs are strings. ``category_paths[id]`` stores
    tuples under ``ids`` and ``names``, both ordered from root to category.
    The example deliberately selects Ukrainian names. This preparation belongs
    to the application; CatLAV only passes its result to field mappings.
    """
    vendor_records = parse_response(_sample("vendors"), ResponseKind.vendors, supplier_config)
    vendors = {str(record["manufacturer_id"]): record["name_uk-UA"] for record in vendor_records}
    groups = _sample("groups")
    validate_response(groups, supplier_config)
    paths: dict[str, dict[str, tuple[str, ...]]] = {}

    def visit(nodes: dict[str, Any], ids: tuple[str, ...], names: tuple[str, ...]) -> None:
        for node in nodes.values():
            category_id = str(node["id"])
            if category_id in paths:
                raise ValueError(f"Ambiguous DEPS category ID: {category_id}")
            id_path = ids + (category_id,)
            name_path = names + (node["name"],)
            paths[category_id] = {"ids": id_path, "names": name_path}
            if node["subcategories"]:
                visit(node["subcategories"], id_path, name_path)

    # У DEPS sample уже имеет форму дерева. Один обход заранее строит пути
    # для всех категорий; при обработке каждого товара повторять его не нужно.
    visit(groups["result"], (), ())
    return MappingContext({"vendors": vendors, "category_paths": paths})


def map_reference_fields() -> list[dict[str, Any]]:
    """Resolve the three implemented reference fields for every saved sample product."""
    context = load_reference_context()
    records = parse_response(_sample("catalog"), ResponseKind.catalog, supplier_config)
    # Выбираем только три готовых правила: остальные поля DEPS ещё содержат TODO.
    # Контекст передаётся явно, отдельно от конфигурации поставщика и credentials.
    mapping = {field: supplier_to_own[field] for field in REFERENCE_FIELDS}
    return map_records(records, supplier_descriptor, mapping, context=context)


def main() -> None:
    products = map_reference_fields()
    print(f"Resolved reference fields for {len(products)} DEPS sample products")
    print(json.dumps(products[0], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
