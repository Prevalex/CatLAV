from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import Any

import pytest

from catlav import (
    FieldSpec,
    ProductDescriptor,
    SupplierParseError,
    SupplierRequestError,
    fetch_and_map_response,
    fetch_and_parse_response,
    fetch_response,
    get_response_kind,
    parse_and_map_response,
    parse_response,
    resolve_request_id,
)


def supplier_config(request: dict[str, Any]) -> dict[str, Any]:
    request.setdefault("response_kind", "catalog")
    return {
        "name": "fixture",
        "requests": {"catalog": request},
    }


@pytest.mark.parametrize(
    ("response_format", "expected"),
    [
        ("text", "Привіт"),
        ("txt", "Привіт"),
    ],
)
def test_reads_text_file_with_open_options(
    tmp_path: Path,
    response_format: str,
    expected: str,
) -> None:
    path = tmp_path / "catalog.txt"
    path.write_text(expected, encoding="utf-16")
    config = supplier_config({
        "source": "file",
        "path": "catalog.txt",
        "response_format": response_format,
        "open_options": {"encoding": "utf-16"},
    })

    assert fetch_response("catalog", config, base_path=tmp_path) == expected


@pytest.mark.parametrize("response_format", ["bytes", "bin"])
def test_reads_binary_file_through_path_or_url_alias(
    tmp_path: Path,
    response_format: str,
) -> None:
    expected = b"\x00\x01CatLAV"
    path = tmp_path / "catalog.bin"
    path.write_bytes(expected)
    config = supplier_config({
        "source": "file",
        "url": path,
        "response_format": response_format,
    })

    assert fetch_response("catalog", config) == expected


def test_formats_file_path_variables_and_decodes_json(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    path.write_text(
        json.dumps({"products": [{"code": "A-1"}]}),
        encoding="utf-8",
    )
    config = supplier_config({
        "source": "file",
        "path": Path("{catalog_dir}") / "catalog.json",
        "response_format": "json",
        "required_variables": ("catalog_dir",),
    })

    result = fetch_response(
        "catalog",
        config,
        variables={"catalog_dir": str(tmp_path)},
    )

    assert result == {"products": [{"code": "A-1"}]}


def test_configured_base_path_resolves_relative_file(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    path.write_text('{"ok": true}', encoding="utf-8")
    config = supplier_config({
        "source": "file",
        "base_path": tmp_path,
        "path": "catalog.json",
        "response_format": "json",
    })

    assert fetch_response("catalog", config) == {"ok": True}


def test_decodes_xml_file(tmp_path: Path) -> None:
    path = tmp_path / "catalog.xml"
    path.write_text(
        "<catalog><product><code>A-1</code></product></catalog>",
        encoding="utf-8",
    )
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "xml",
    })

    result = fetch_response("catalog", config)

    assert result["catalog"]["product"]["code"] == "A-1"


def test_reads_csv_as_lists_with_reader_options(tmp_path: Path) -> None:
    path = tmp_path / "catalog.csv"
    path.write_text("code;name\nA-1;Alpha\n", encoding="utf-8")
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "csv_list",
        "open_options": {"encoding": "utf-8", "newline": ""},
        "reader_options": {"delimiter": ";"},
    })

    assert fetch_response("catalog", config) == [
        ["code", "name"],
        ["A-1", "Alpha"],
    ]


def test_reads_csv_as_dicts(tmp_path: Path) -> None:
    path = tmp_path / "catalog.csv"
    path.write_text("code,name\nA-1,Alpha\nB-2,Beta\n", encoding="utf-8")
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "csv_dict",
    })

    assert fetch_response("catalog", config) == [
        {"code": "A-1", "name": "Alpha"},
        {"code": "B-2", "name": "Beta"},
    ]


class SourceKey(StrEnum):
    code = "code"
    name = "name"


def test_csv_dict_runs_through_catalog_conversion(tmp_path: Path) -> None:
    path = tmp_path / "catalog.csv"
    path.write_text("code,name\nA-1,Alpha\n", encoding="utf-8")
    descriptor = ProductDescriptor({
        SourceKey.code: FieldSpec(SourceKey.code, str, None, ""),
        SourceKey.name: FieldSpec(SourceKey.name, str, None, ""),
    })
    config = {
        "name": "fixture",
        "error": None,
        "parsers": {
            "catalog": {"kind": "items", "path": "$[*]"},
        },
        "mappings": {
            "catalog": {
                "source_descriptor": descriptor,
                "mapping": {
                    "PartNum": lambda row, context: row[SourceKey.code],
                    "PartName": lambda row, context: row[SourceKey.name],
                },
            },
        },
        "requests": {
            "daily_price": {
                "response_kind": "catalog",
                "source": "file",
                "path": "catalog.csv",
                "response_format": "csv_dict",
            },
        },
    }

    products = fetch_and_map_response("daily_price", config, base_path=tmp_path)

    assert products == [{"PartNum": "A-1", "PartName": "Alpha"}]


def test_request_id_is_independent_from_response_kind() -> None:
    config = supplier_config({
        "response_kind": "groups",
        "source": "file",
        "path": "groups.json",
        "response_format": "json",
    })
    config["requests"]["category_taxonomy"] = config["requests"].pop("catalog")

    assert get_response_kind("category_taxonomy", config) == "groups"
    assert resolve_request_id(config, "groups") == "category_taxonomy"


def test_custom_request_id_requires_response_kind(tmp_path: Path) -> None:
    path = tmp_path / "rates.json"
    path.write_text('{"USD": 42}', encoding="utf-8")
    config = {
        "name": "fixture",
        "requests": {
            "rates": {
                "source": "file",
                "path": path,
                "response_format": "json",
            },
        },
    }

    with pytest.raises(SupplierRequestError, match="не определяет response_kind"):
        fetch_response("rates", config)


def test_every_request_requires_response_kind() -> None:
    config = supplier_config({
        "source": "file",
        "path": "catalog.json",
        "response_format": "json",
    })
    del config["requests"]["catalog"]["response_kind"]

    with pytest.raises(SupplierRequestError, match="не определяет response_kind"):
        get_response_kind("catalog", config)


def test_parser_schemas_must_be_nested_under_parsers() -> None:
    config = {
        "name": "fixture",
        "catalog": {"kind": "items", "path": "$[*]"},
    }

    with pytest.raises(SupplierParseError, match="parsers должен быть Mapping"):
        parse_response([{"code": "A-1"}], "catalog", config)


def test_engine_accepts_an_application_defined_response_kind() -> None:
    config = {
        "name": "fixture",
        "parsers": {
            "availability": {
                "kind": "items",
                "path": "$.rows[*]",
            },
        },
    }

    assert parse_response(
        {"rows": [{"sku": "A-1", "stock": 3}]},
        "availability",
        config,
    ) == [{"sku": "A-1", "stock": 3}]


def test_multiple_catalog_requests_require_explicit_request_id() -> None:
    config = {
        "name": "fixture",
        "requests": {
            "w300": {"response_kind": "catalog"},
            "w600": {"response_kind": "catalog"},
        },
    }

    with pytest.raises(SupplierRequestError, match="несколько запросов"):
        resolve_request_id(config, "catalog")

    assert (
        resolve_request_id(config, "catalog", request_id="w600")
        == "w600"
    )


def test_response_kind_without_parser_cannot_run_parse_stage(tmp_path: Path) -> None:
    path = tmp_path / "currency.json"
    path.write_text('{"USD": 42}', encoding="utf-8")
    config = {
        "name": "fixture",
        "parsers": {},
        "requests": {
            "rates": {
                "response_kind": "currency",
                "source": "file",
                "path": path,
                "response_format": "json",
            },
        },
    }

    with pytest.raises(
        SupplierParseError,
        match="parser для response_kind='currency' не настроен",
    ):
        fetch_and_parse_response("rates", config)


def test_extended_kind_can_run_configured_parse_and_mapping_stages(
    tmp_path: Path,
) -> None:
    class ContentKey(StrEnum):
        sku = "sku"
        weight = "weight"

    path = tmp_path / "content.json"
    path.write_text(
        '{"content": [{"sku": "A-1", "weight": "2"}]}',
        encoding="utf-8",
    )
    descriptor = ProductDescriptor({
        ContentKey.sku: FieldSpec(ContentKey.sku, str, None, ""),
        ContentKey.weight: FieldSpec(ContentKey.weight, int, int, ""),
    })
    config = {
        "name": "fixture",
        "error": None,
        "parsers": {
            "extended": {"kind": "items", "path": "$.content[*]"},
        },
        "mappings": {
            "extended": {
                "source_descriptor": descriptor,
                "mapping": {
                    "PartNum": lambda row, context: row[ContentKey.sku],
                    "Weight": lambda row, context: row[ContentKey.weight],
                },
            },
        },
        "requests": {
            "content": {
                "response_kind": "extended",
                "source": "file",
                "path": path,
                "response_format": "json",
            },
        },
    }

    records = fetch_and_map_response("content", config)
    decoded = json.loads(path.read_text(encoding="utf-8"))

    assert records == [{"PartNum": "A-1", "Weight": 2}]
    assert parse_and_map_response(decoded, "extended", config) == records
    assert decoded["content"][0]["weight"] == "2"


def test_mapping_stage_requires_mapping_for_response_kind(tmp_path: Path) -> None:
    path = tmp_path / "rates.json"
    path.write_text('[{"code": "USD"}]', encoding="utf-8")
    config = {
        "name": "fixture",
        "parsers": {
            "currency": {"kind": "items", "path": "$[*]"},
        },
        "mappings": {},
        "requests": {
            "rates": {
                "response_kind": "currency",
                "source": "file",
                "path": path,
                "response_format": "json",
            },
        },
    }

    with pytest.raises(
        SupplierParseError,
        match="mapping для response_kind='currency' не настроен",
    ):
        fetch_and_map_response("rates", config)


def create_xlsx(path: Path) -> None:
    openpyxl = pytest.importorskip("openpyxl")
    workbook = openpyxl.Workbook()
    workbook.active.title = "Ignored"
    worksheet = workbook.create_sheet("Products")
    worksheet.append(["Generated catalog"])
    worksheet.append(["code", "name", "price"])
    worksheet.append(["A-1", "Alpha", 10.5])
    worksheet.append([None, None, None])
    worksheet.append(["B-2", "Beta", 20])
    workbook.save(path)
    workbook.close()


def test_reads_selected_xlsx_sheet_as_lists(tmp_path: Path) -> None:
    path = tmp_path / "catalog.xlsx"
    create_xlsx(path)
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "xlsx_list",
        "sheet_name": "Products",
    })

    rows = fetch_response("catalog", config)

    assert rows == [
        ["Generated catalog", None, None],
        ["code", "name", "price"],
        ["A-1", "Alpha", 10.5],
        ["B-2", "Beta", 20],
    ]


def test_reads_selected_xlsx_sheet_as_dicts(tmp_path: Path) -> None:
    path = tmp_path / "catalog.xlsx"
    create_xlsx(path)
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "xlsx_dict",
        "sheet_name": "Products",
        "header_row": 2,
        "load_options": {
            "data_only": True,
            "read_only": True,
        },
    })

    rows = fetch_response("catalog", config)

    assert rows == [
        {"code": "A-1", "name": "Alpha", "price": 10.5},
        {"code": "B-2", "name": "Beta", "price": 20},
    ]


def test_xlsx_alias_means_xlsx_list(tmp_path: Path) -> None:
    path = tmp_path / "catalog.xlsx"
    create_xlsx(path)
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "xlsx",
        "sheet_name": 1,
    })

    rows = fetch_response("catalog", config)

    assert rows[0] == ["Generated catalog", None, None]


def test_xlsx_reports_missing_sheet(tmp_path: Path) -> None:
    path = tmp_path / "catalog.xlsx"
    create_xlsx(path)
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "xlsx_dict",
        "sheet_name": "Missing",
    })

    with pytest.raises(SupplierRequestError, match="нет листа 'Missing'"):
        fetch_response("catalog", config)


def test_missing_file_is_wrapped_with_supplier_context(tmp_path: Path) -> None:
    config = supplier_config({
        "source": "file",
        "path": "missing.json",
        "response_format": "json",
    })

    with pytest.raises(
        SupplierRequestError,
        match=r"fixture: файл запроса 'catalog'",
    ):
        fetch_response("catalog", config, base_path=tmp_path)


def test_unknown_file_format_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "catalog.dat"
    path.write_text("data", encoding="utf-8")
    config = supplier_config({
        "source": "file",
        "path": path,
        "response_format": "unknown",
    })

    with pytest.raises(SupplierRequestError, match="Неизвестный формат"):
        fetch_response("catalog", config)


class FakeResponse:
    text = '{"ok": true}'
    content = text.encode()

    def raise_for_status(self) -> None:
        return None


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, Any]]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> FakeResponse:
        self.calls.append((method, url, kwargs))
        return FakeResponse()


def test_existing_http_contract_remains_compatible() -> None:
    client = FakeClient()
    config = supplier_config({
        "source": "http",
        "method": "POST",
        "url": "https://example.test/catalog",
        "response_format": "json",
        "json": {"request": "catalog"},
        "timeout": 120,
    })

    result = fetch_response("catalog", config, timeout=5, client=client)

    assert result == {"ok": True}
    assert client.calls == [
        (
            "POST",
            "https://example.test/catalog",
            {"json": {"request": "catalog"}, "timeout": 5},
        ),
    ]
