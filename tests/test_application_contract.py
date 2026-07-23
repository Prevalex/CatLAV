from __future__ import annotations

import json
from pathlib import Path

import pytest

from application.settings import catlav
from catlav import (
    DuplicateSupplierError,
    SupplierParseError,
    SupplierNotFoundError,
    SupplierRegistry,
    validate_response,
)


SAMPLES = Path(__file__).parents[1] / "application" / "samples"


def test_application_registers_selected_suppliers() -> None:
    assert tuple(catlav.suppliers) == ("asb", "erc", "mti", "muk")


def test_facade_parses_catalog_by_supplier_name() -> None:
    data = json.loads((SAMPLES / "erc.cat.in.json").read_text(encoding="utf-8"))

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
