from __future__ import annotations

import json
from copy import deepcopy
from enum import StrEnum
from typing import Any, Mapping

import pytest

from catlav import (
    CatLAV,
    FieldSpec,
    MappingContext,
    ProductDescriptor,
    SupplierRegistry,
    fetch_and_map_response,
    map_records,
    parse_and_map_response,
)
from catlav.converters import to_int


class SourceKey(StrEnum):
    vendor_id = "vendor_id"


DESCRIPTOR = ProductDescriptor(
    {
        SourceKey.vendor_id: FieldSpec(SourceKey.vendor_id, int, to_int, "integer"),
    }
)
RESPONSE = {"rows": [{"vendor_id": "3"}]}


def supplier_config() -> dict[str, Any]:
    return {
        "name": "demo",
        "parsers": {"inventory": {"kind": "items", "path": "$.rows[*]"}},
        "mappings": {
            "inventory": {
                "source_descriptor": DESCRIPTOR,
                "mapping": {
                    "vendor": lambda record, context: context["vendors"][record["vendor_id"]]
                },
            }
        },
        "requests": {
            "download": {
                "response_kind": "inventory",
                "method": "GET",
                "source": "http",
                "url": "https://supplier.example/catalog",
                "response_format": "json",
                "params": {"token": "{auth}"},
                "required_variables": ("auth",),
            }
        },
    }


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> FakeClient:
        self.calls.append({"method": method, "url": url, **kwargs})
        return self

    text = json.dumps(RESPONSE)
    content = text.encode("utf-8")

    def raise_for_status(self) -> None:
        pass


@pytest.mark.parametrize("api", ["records", "parse", "fetch", "facade_parse", "facade_fetch"])
def test_every_mapping_api_receives_resources_after_source_conversion(api: str) -> None:
    config = supplier_config()
    context = {"vendors": {3: "Acme"}}
    client = FakeClient()
    original = deepcopy(RESPONSE)
    facade = CatLAV(registry=SupplierRegistry(response_kinds=("inventory",)).register(config))

    if api == "records":
        products = map_records(
            RESPONSE["rows"],
            DESCRIPTOR,
            config["mappings"]["inventory"]["mapping"],
            context=context,
        )
    elif api == "parse":
        products = parse_and_map_response(RESPONSE, "inventory", config, context=context)
    elif api == "fetch":
        products = fetch_and_map_response(
            "download", config, context=context, client=client, variables={"auth": "test-token"}
        )
    elif api == "facade_parse":
        products = facade.parse_and_map("demo", RESPONSE, "inventory", context=context)
    else:
        products = facade.fetch_and_map(
            "demo", "download", context=context, client=client, variables={"auth": "test-token"}
        )

    assert products == [{"vendor": "Acme"}]
    assert RESPONSE == original
    if client.calls:
        # Контекст содержит справочники, а не параметры запроса к поставщику.
        assert client.calls == [
            {
                "method": "GET",
                "url": "https://supplier.example/catalog",
                "params": {"token": "test-token"},
                "timeout": 120,
            }
        ]


def test_context_protects_resource_names_without_copying_resource_objects() -> None:
    tree = object()
    resources = {"categories": tree}
    context = MappingContext(resources)
    resources.clear()

    assert list(context) == ["categories"]
    assert len(context) == 1
    assert context["categories"] is tree
    with pytest.raises(TypeError):
        context["categories"] = object()  # type: ignore[index]
    with pytest.raises(KeyError, match="vendors"):
        _ = context["vendors"]


@pytest.mark.parametrize("resources", [[], "vendors", 1])
def test_context_rejects_non_mapping_resources(resources: Any) -> None:
    with pytest.raises(TypeError, match="Mapping"):
        MappingContext(resources)


def test_all_fields_and_records_share_one_context_but_the_next_call_gets_a_new_one() -> None:
    received: list[MappingContext] = []

    def capture(record: Mapping[str, Any], context: MappingContext) -> int:
        received.append(context)
        return record["vendor_id"]

    mapping = {"first": capture, "second": capture}
    records = [{"vendor_id": "3"}, {"vendor_id": "4"}]
    supplied = MappingContext({"batch": "first"})
    map_records(records, DESCRIPTOR, mapping, context=supplied)
    first_context = received[0]

    assert all(context is first_context for context in received)
    assert first_context is not supplied
    assert first_context["batch"] == "first"
    received.clear()
    map_records(records, DESCRIPTOR, mapping)
    assert received[0] is not first_context
    assert dict(received[0]) == {}


def test_repeated_mapping_uses_only_the_resources_of_its_current_call() -> None:
    mapping = supplier_config()["mappings"]["inventory"]["mapping"]

    assert map_records(
        RESPONSE["rows"], DESCRIPTOR, mapping, context={"vendors": {3: "First"}}
    ) == [{"vendor": "First"}]
    assert map_records(
        RESPONSE["rows"], DESCRIPTOR, mapping, context={"vendors": {3: "Second"}}
    ) == [{"vendor": "Second"}]
    with pytest.raises(KeyError, match="vendors"):
        map_records(RESPONSE["rows"], DESCRIPTOR, mapping)


def test_one_argument_mapping_is_not_silently_accepted() -> None:
    legacy_mapping: Any = {"vendor": lambda record: record["vendor_id"]}
    with pytest.raises(TypeError):
        map_records(RESPONSE["rows"], DESCRIPTOR, legacy_mapping)
