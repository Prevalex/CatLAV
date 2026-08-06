from __future__ import annotations

import inspect

import pytest

import catlav
from application.catalog_config.schema import OwnKey
from catlav import CatLAV, CatLAVSettings, DumpingClient, ProductDescriptor, SupplierRegistry
from catlav import converters
from catlav.schema import is_valid_typ


@pytest.mark.parametrize(
    "name",
    catlav.__all__,
)
def test_exported_runtime_api_has_a_docstring(name: str) -> None:
    assert inspect.getdoc(getattr(catlav, name)), name


@pytest.mark.parametrize(
    "member",
    [
        CatLAVSettings.create_registry,
        CatLAV.config,
        CatLAV.fetch,
        CatLAV.fetch_and_parse,
        CatLAV.fetch_and_map,
        CatLAV.response_kinds,
        CatLAV.resolve_request,
        CatLAV.parse,
        CatLAV.parse_and_map,
        SupplierRegistry.response_kinds,
        SupplierRegistry.register,
        SupplierRegistry.register_module,
        SupplierRegistry.register_package,
        ProductDescriptor.entries,
        ProductDescriptor.dict_view,
        ProductDescriptor.validate,
        ProductDescriptor.validate_entry,
        DumpingClient.request_path,
        DumpingClient.response_path,
        DumpingClient.response_metadata_path,
        DumpingClient.request,
        DumpingClient.record_decoded,
        DumpingClient.close,
        is_valid_typ,
        converters.to_any,
        converters.to_bool,
        converters.to_str,
        converters.to_int,
        converters.to_float,
        converters.to_bool_none,
        converters.to_int_none,
        converters.to_float_none,
        converters.to_str_none,
    ],
)
def test_public_building_blocks_have_contract_docstrings(member: object) -> None:
    assert inspect.getdoc(member)


def test_application_own_schema_has_a_contract_docstring() -> None:
    assert inspect.getdoc(OwnKey)
