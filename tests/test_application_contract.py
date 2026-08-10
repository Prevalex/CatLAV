from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import catlav as catlav_library
from application.catalog_config.request_ids import REQUEST_IDS, RequestId
from application.catalog_config.response_kinds import RESPONSE_KINDS, ResponseKind
from application.catalog_config.settings import catlav_settings
from application.runtime import catlav
from application.web_smoke_test import configured_cases
from catlav import (
    DuplicateSupplierError,
    SupplierConfigError,
    SupplierParseError,
    SupplierNotFoundError,
    SupplierRegistry,
    get_response_kind,
    validate_response,
)


SAMPLES = Path(__file__).parents[1] / "application" / "samples"


def test_application_registers_selected_suppliers() -> None:
    assert tuple(catlav.suppliers) == ("asb", "erc", "mti", "muk")


def test_application_declares_its_response_kind_vocabulary() -> None:
    assert catlav_settings.response_kinds == RESPONSE_KINDS
    assert catlav_settings.supplier_packages == (
        "application.catalog_config.suppliers",
    )
    assert catlav.response_kinds == ("catalog", "groups", "extended", "rate")


def test_supplier_configs_use_declared_application_request_ids() -> None:
    configured_ids = {
        request_id
        for config in catlav.suppliers.values()
        for request_id in config["requests"]
    }

    assert all(isinstance(request_id, RequestId) for request_id in configured_ids)
    assert configured_ids <= set(REQUEST_IDS)


def test_catalog_config_import_does_not_construct_runtime() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import sys; "
                "import application.catalog_config.request_ids; "
                "import application.catalog_config.settings; "
                "assert 'application.runtime' not in sys.modules; "
                "assert not any("
                "name.startswith('application.catalog_config.suppliers.') "
                "for name in sys.modules)"
            ),
        ],
        cwd=Path(__file__).parents[1],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr


def test_library_does_not_define_application_response_semantics() -> None:
    assert not hasattr(catlav_library, "ResponseKind")
    assert not hasattr(catlav_library.CatLAV, "fetch_catalog")
    assert not hasattr(catlav_library.CatLAV, "parse_catalog")
    assert not hasattr(catlav_library, "fetch_catalog_to_own")
    assert not hasattr(catlav_library, "parse_catalog_to_own")
    assert not hasattr(catlav_library, "convert_products_to_own")


def test_application_requests_declare_semantic_kinds() -> None:
    expected = {
        "asb": {RequestId.catalog: "catalog"},
        "erc": {
            RequestId.catalog: "catalog",
            RequestId.currency: "rate",
            RequestId.groups: "groups",
        },
        "mti": {RequestId.catalog: "catalog", RequestId.groups: "groups"},
        "muk": {
            RequestId.catalog: "catalog",
            RequestId.currency: "rate",
            RequestId.groups: "groups",
        },
    }

    assert {
        supplier: {
            request_id: get_response_kind(request_id, catlav.config(supplier))
            for request_id in catlav.config(supplier)["requests"]
        }
        for supplier in catlav.suppliers
    } == expected
    assert catlav.resolve_request("mti", ResponseKind.groups) == RequestId.groups
    assert get_response_kind("catalog", catlav.config("asb")) == ResponseKind.catalog


def test_supplier_request_urls_are_application_runtime_variables() -> None:
    expected = {
        ("asb", RequestId.catalog): "asb_catalog_url",
        ("erc", RequestId.catalog): "erc_catalog_url",
        ("erc", RequestId.currency): "erc_currency_url",
        ("erc", RequestId.groups): "erc_groups_url",
        ("mti", RequestId.catalog): "mti_catalog_url",
        ("mti", RequestId.groups): "mti_groups_url",
        ("muk", RequestId.catalog): "muk_catalog_url",
        ("muk", RequestId.currency): "muk_currency_url",
        ("muk", RequestId.groups): "muk_groups_url",
    }

    for (supplier, request_id), variable_name in expected.items():
        request = catlav.config(supplier)["requests"][request_id]
        assert request["url"] == f"{{{variable_name}}}"
        assert variable_name in request["required_variables"]


def test_web_smoke_discovers_current_request_ids_without_network() -> None:
    assert configured_cases() == [
        ("asb", "catalog"),
        ("erc", "catalog"),
        ("erc", "currency"),
        ("erc", "groups"),
        ("mti", "catalog"),
        ("mti", "groups"),
        ("muk", "catalog"),
        ("muk", "currency"),
        ("muk", "groups"),
    ]


def test_facade_maps_configured_response_by_supplier_name() -> None:
    data = json.loads(
        (SAMPLES / "erc.catalog.in.json").read_text(encoding="utf-8")
    )

    products = catlav.parse_and_map("erc", data, ResponseKind.catalog)

    assert len(products) == 10
    assert products[0]["DistName"] == "erc"
    assert products[0]["PartNum"] == "0-10-018"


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
    custom_app = catlav_library.CatLAV(registry=registry)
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


def test_facade_reports_unknown_supplier() -> None:
    with pytest.raises(SupplierNotFoundError, match="Available: asb, erc, mti, muk"):
        catlav.config("missing")


def test_validate_response_supports_transport_only_requests() -> None:
    error = {
        "IsError": True,
        "ResultMessages": "Invalid credentials",
        "ErrorCode": 401,
    }

    with pytest.raises(SupplierParseError, match="Invalid credentials"):
        validate_response(error, catlav.config("erc"))  # type: ignore[arg-type]
