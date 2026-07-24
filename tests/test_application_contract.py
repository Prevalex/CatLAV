from __future__ import annotations

import json
from pathlib import Path

import pytest

from application.settings import catlav
from application.web_smoke_test import configured_cases
from catlav import (
    DuplicateSupplierError,
    SupplierParseError,
    SupplierNotFoundError,
    SupplierRegistry,
    get_response_kind,
    validate_response,
)


SAMPLES = Path(__file__).parents[1] / "application" / "samples"


def test_application_registers_selected_suppliers() -> None:
    assert tuple(catlav.suppliers) == ("asb", "erc", "mti", "muk")


def test_application_requests_declare_semantic_kinds() -> None:
    expected = {
        "asb": {"catalog": "catalog"},
        "erc": {
            "catalog": "catalog",
            "currency": "currency",
            "groups": "groups",
        },
        "mti": {"catalog": "catalog", "groups": "groups"},
        "muk": {
            "catalog": "catalog",
            "currency": "currency",
            "groups": "groups",
        },
    }

    assert {
        supplier: {
            request_id: get_response_kind(request_id, catlav.config(supplier))
            for request_id in catlav.config(supplier)["requests"]
        }
        for supplier in catlav.suppliers
    } == expected
    assert catlav.resolve_request("mti", "groups") == "groups"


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


def test_facade_parses_catalog_by_supplier_name() -> None:
    data = json.loads(
        (SAMPLES / "erc.catalog.in.json").read_text(encoding="utf-8")
    )

    products = catlav.parse_catalog("erc", data)

    assert len(products) == 10
    assert products[0]["DistName"] == "erc"
    assert products[0]["PartNum"] == "0-10-018"


def test_registry_rejects_duplicate_names() -> None:
    registry = SupplierRegistry().register({"name": "demo"})

    with pytest.raises(DuplicateSupplierError):
        registry.register({"name": "DEMO"})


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
