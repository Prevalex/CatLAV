"""Public API for the CatLAV supplier-catalog library."""

from .application import CatLAV, CatLAVSettings
from .context import MappingContext
from .dumping import DumpingClient
from .engine import (
    MappingRule,
    RequestContext,
    RequestRule,
    SupplierParseError,
    SupplierRequestError,
    fetch_and_map_response,
    fetch_and_parse_response,
    fetch_response,
    get_response_kind,
    map_records,
    parse_and_map_response,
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
    "MappingContext",
    "ProductDescriptor",
    "RequestContext",
    "RequestRule",
    "SupplierConfigError",
    "SupplierNotFoundError",
    "SupplierParseError",
    "SupplierRegistry",
    "SupplierRequestError",
    "fetch_and_map_response",
    "fetch_and_parse_response",
    "fetch_response",
    "get_response_kind",
    "map_records",
    "parse_and_map_response",
    "parse_response",
    "resolve_request_id",
    "validate_response",
]
