from __future__ import annotations

from typing import Any

import pytest

from application.catalog_config.suppliers.asb.helpers import (
    ASB_LIFETIME_WARRANTY,
    asb_on_stock,
    asb_warranty_unit,
)
from application.catalog_config.suppliers.asb.schema import SupplierKey as AsbKey
from application.catalog_config.suppliers.erc.helpers import (
    erc_discount,
    erc_on_stock,
)
from application.catalog_config.suppliers.erc.schema import SupplierKey as ErcKey
from application.catalog_config.suppliers.mti.helpers import _mti_n
from application.catalog_config.suppliers.muk.helpers import (
    muk_no_min_order,
    muk_on_the_way,
)
from application.catalog_config.suppliers.muk.schema import SupplierKey as MukKey


@pytest.mark.parametrize(
    ("availability", "price", "expected"),
    [
        ("Достаточно", 10.0, True),
        ("Мало", 10.0, True),
        ("Нет", 10.0, False),
        ("Достаточно", 0.0, False),
    ],
)
def test_asb_stock_requires_available_status_and_nonzero_price(
    availability: str,
    price: float,
    expected: bool,
) -> None:
    record = {
        AsbKey.AVAIL: availability,
        AsbKey.MY_PRICE: price,
    }

    assert asb_on_stock(record) is expected


@pytest.mark.parametrize(
    ("term", "expected"),
    [
        (None, ""),
        (ASB_LIFETIME_WARRANTY, "lifetime"),
        (24, "M"),
    ],
)
def test_asb_warranty_unit_preserves_lifetime_sentinel(
    term: int | None,
    expected: str,
) -> None:
    assert asb_warranty_unit({AsbKey.WARRANTYTERM: term}) == expected


@pytest.mark.parametrize(
    ("summary_stock", "warehouse_quantity", "expected"),
    [
        (False, "0", False),
        (False, "3", True),
        (True, "0", True),
    ],
)
def test_erc_stock_uses_summary_flag_or_warehouse_five(
    summary_stock: bool,
    warehouse_quantity: str,
    expected: bool,
) -> None:
    record: dict[str, Any] = {
        ErcKey.stock: summary_stock,
        ErcKey.whs: [{"id": 5, "q": warehouse_quantity}],
    }

    assert erc_on_stock(record) is expected


def test_erc_stock_rejects_record_without_required_warehouse_five() -> None:
    record: dict[str, Any] = {
        ErcKey.stock: False,
        ErcKey.whs: [{"id": 4, "q": "2"}],
        ErcKey.code: "A-1",
        ErcKey.gname: "Product",
    }

    with pytest.raises(ValueError, match='ключ "5"'):
        erc_on_stock(record)


@pytest.mark.parametrize(
    ("warehouses", "vendor", "expected"),
    [
        ([{"id": 44, "q": "1"}], "Vendor", True),
        ([{"id": 55, "q": "1"}], "Vendor", True),
        ([{"id": 1, "q": "1"}], "!Розпродаж", True),
        ([{"id": 1, "q": "1"}], "Vendor", False),
    ],
)
def test_erc_discount_uses_clearance_warehouses_or_vendor_marker(
    warehouses: list[dict[str, Any]],
    vendor: str,
    expected: bool,
) -> None:
    record: dict[str, Any] = {
        ErcKey.whs: warehouses,
        ErcKey.reserve: 0,
        ErcKey.vendor: vendor,
    }

    assert erc_discount(record) is expected


def test_mti_notebook_name_normalizes_screen_and_amd_search_terms() -> None:
    normalized = _mti_n("ноутбук 15.6 ASUS /R7 7735U")

    assert '15.6"' in normalized
    assert "/R7-7735U" in normalized


@pytest.mark.parametrize(
    ("expected_quantity", "transit_quantity", "expected"),
    [
        (0, 0, False),
        (1, 0, True),
        (0, 1, True),
    ],
)
def test_muk_on_the_way_uses_expected_or_transit_quantity(
    expected_quantity: int,
    transit_quantity: int,
    expected: bool,
) -> None:
    record = {
        MukKey.EXPECTED: expected_quantity,
        MukKey.TRANSIT: transit_quantity,
    }

    assert muk_on_the_way(record) is expected


@pytest.mark.parametrize(
    ("category_one", "category_two", "expected"),
    [
        ("Программное обеспечение", "Операционные системы", True),
        ("Компьютеры", "Программное обеспечение", True),
        ("Компьютеры", "Ноутбуки", False),
    ],
)
def test_muk_minimum_order_exemption_applies_to_either_category_level(
    category_one: str,
    category_two: str,
    expected: bool,
) -> None:
    record = {
        MukKey.KOD1: category_one,
        MukKey.KOD2: category_two,
    }

    assert muk_no_min_order(record) is expected
