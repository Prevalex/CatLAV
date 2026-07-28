"""Public API for the CatLAV supplier-catalog library."""

from .application import CatLAV, CatLAVSettings
from .dumping import DumpingClient
from .engine import (
    MappingRule,
    RequestContext,
    RequestRule,
    ResponseKind,
    SupplierParseError,
    SupplierRequestError,
    convert_products_to_own,
    fetch_and_map_response,
    fetch_and_parse_response,
    fetch_catalog_to_own,
    fetch_response,
    get_response_kind,
    map_records,
    parse_and_map_response,
    parse_catalog_to_own,
    parse_response,
    resolve_request_id,
    validate_response,
)
from .registry import (
    DuplicateSupplierError,
    SupplierConfigError,
    SupplierNotFoundError,
    SupplierRegistry,
)
from .schema import FieldSpec, ProductDescriptor

__all__ = [
    "CatLAV",
    "CatLAVSettings",
    "DuplicateSupplierError",
    "DumpingClient",
    "FieldSpec",
    "MappingRule",
    "ProductDescriptor",
    "RequestContext",
    "RequestRule",
    "ResponseKind",
    "SupplierConfigError",
    "SupplierNotFoundError",
    "SupplierParseError",
    "SupplierRegistry",
    "SupplierRequestError",
    "convert_products_to_own",
    "fetch_and_map_response",
    "fetch_and_parse_response",
    "fetch_catalog_to_own",
    "fetch_response",
    "get_response_kind",
    "map_records",
    "parse_and_map_response",
    "parse_catalog_to_own",
    "parse_response",
    "resolve_request_id",
    "validate_response",
]
