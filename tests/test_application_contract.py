from __future__ import annotations

import pytest

import catlav as catlav_library
from catlav import (
    CatLAV,
    DuplicateSupplierError,
    SupplierConfigError,
    SupplierNotFoundError,
    SupplierRegistry,
)


def test_library_does_not_define_application_response_semantics() -> None:
    assert not hasattr(catlav_library, "ResponseKind")
    assert not hasattr(CatLAV, "fetch_catalog")
    assert not hasattr(CatLAV, "parse_catalog")
    assert not hasattr(catlav_library, "fetch_catalog_to_own")
    assert not hasattr(catlav_library, "parse_catalog_to_own")
    assert not hasattr(catlav_library, "convert_products_to_own")


def test_registry_rejects_duplicate_names() -> None:
    registry = SupplierRegistry(response_kinds=("catalog",)).register(
        {"name": "demo"}
    )

    with pytest.raises(DuplicateSupplierError):
        registry.register({"name": "DEMO"})


def test_registry_accepts_an_application_defined_kind() -> None:
    registry = SupplierRegistry(response_kinds=("availability",))

    registry.register({
        "name": "demo",
        "requests": {
            "stock": {
                "response_kind": "availability",
            },
        },
        "parsers": {
            "availability": {
                "kind": "items",
                "path": "$.rows[*]",
            },
        },
    })

    assert registry.response_kinds == ("availability",)
    custom_app = CatLAV(registry=registry)
    assert custom_app.parse(
        "demo",
        {"rows": [{"sku": "A-1", "stock": 3}]},
        "availability",
    ) == [{"sku": "A-1", "stock": 3}]


@pytest.mark.parametrize("section_name", ["parsers", "mappings"])
def test_registry_rejects_an_undeclared_processing_kind(
    section_name: str,
) -> None:
    registry = SupplierRegistry(response_kinds=("catalog",))

    with pytest.raises(SupplierConfigError, match="не объявлен приложением"):
        registry.register({
            "name": "demo",
            section_name: {
                "availability": {},
            },
        })


def test_registry_rejects_an_undeclared_request_kind() -> None:
    registry = SupplierRegistry(response_kinds=("catalog",))

    with pytest.raises(SupplierConfigError, match="не объявлен приложением"):
        registry.register({
            "name": "demo",
            "requests": {
                "stock": {
                    "response_kind": "availability",
                },
            },
        })


def test_registry_rejects_a_request_without_response_kind() -> None:
    registry = SupplierRegistry(response_kinds=("catalog",))

    with pytest.raises(SupplierConfigError, match="не определяет response_kind"):
        registry.register({
            "name": "demo",
            "requests": {
                "price": {
                    "source": "file",
                },
            },
        })


def test_registry_rejects_duplicate_response_kind_declarations() -> None:
    with pytest.raises(SupplierConfigError, match="объявлен повторно"):
        SupplierRegistry(response_kinds=("catalog", "catalog"))


def test_registry_rejects_a_noncanonical_response_kind_declaration() -> None:
    with pytest.raises(SupplierConfigError, match="canonical form 'catalog'"):
        SupplierRegistry(response_kinds=("Catalog",))


def test_facade_reports_unknown_supplier_from_its_own_registry() -> None:
    registry = SupplierRegistry(response_kinds=("catalog",)).register(
        {"name": "demo"}
    )
    app = CatLAV(registry=registry)

    with pytest.raises(SupplierNotFoundError, match="Available: demo"):
        app.config("missing")
