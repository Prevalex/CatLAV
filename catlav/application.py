"""Declarative application setup and a supplier-name based facade."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .engine import (
    ResponseKind,
    fetch_and_map_response,
    fetch_and_parse_response,
    fetch_catalog_to_own,
    fetch_response,
    parse_and_map_response,
    parse_catalog_to_own,
    parse_response,
    resolve_request_id,
)
from .registry import SupplierRegistry


@dataclass(frozen=True, slots=True)
class CatLAVSettings:
    """Declare where an application keeps its supplier config packages."""

    supplier_packages: tuple[str, ...] = ()
    supplier_modules: tuple[str, ...] = ()

    def create_registry(self) -> SupplierRegistry:
        registry = SupplierRegistry()
        for package in self.supplier_packages:
            registry.register_package(package)
        for module in self.supplier_modules:
            registry.register_module(module)
        return registry


class CatLAV:
    """Bind the generic engine to the suppliers selected by an application."""

    def __init__(
        self,
        settings: CatLAVSettings | None = None,
        *,
        registry: SupplierRegistry | None = None,
    ) -> None:
        if settings is not None and registry is not None:
            raise ValueError("Pass settings or registry, not both.")
        self.settings = settings or CatLAVSettings()
        self.suppliers = (
            registry if registry is not None else self.settings.create_registry()
        )

    def config(self, supplier: str) -> Mapping[str, Any]:
        return self.suppliers[supplier]

    def fetch(self, supplier: str, request_id: str, **kwargs: Any) -> Any:
        return fetch_response(request_id, self.config(supplier), **kwargs)

    def fetch_and_parse(
        self,
        supplier: str,
        request_id: str,
        **kwargs: Any,
    ) -> list[Any]:
        return fetch_and_parse_response(
            request_id,
            self.config(supplier),  # type: ignore[arg-type]
            **kwargs,
        )

    def fetch_and_map(
        self,
        supplier: str,
        request_id: str,
        **kwargs: Any,
    ) -> list[dict[str, Any]]:
        """Fetch, parse, and map a request through its configured response kind."""
        return fetch_and_map_response(
            request_id,
            self.config(supplier),  # type: ignore[arg-type]
            **kwargs,
        )

    def fetch_catalog(
        self,
        supplier: str,
        *,
        request_id: str | None = None,
        **kwargs: Any,
    ) -> list[dict[str, Any]]:
        """
        Temporarily fetch and map the configured ``catalog`` response.

        This compatibility wrapper may be removed after application code and
        documented examples migrate to :meth:`fetch_and_map` and its
        compatibility window ends, in the next explicitly coordinated breaking
        release.
        """
        return fetch_catalog_to_own(
            self.config(supplier),  # type: ignore[arg-type]
            request_id=request_id,
            **kwargs,
        )

    def resolve_request(
        self,
        supplier: str,
        response_kind: ResponseKind | str,
        *,
        request_id: str | None = None,
    ) -> str:
        return resolve_request_id(
            self.config(supplier),
            response_kind,
            request_id=request_id,
        )

    def parse(
        self,
        supplier: str,
        data: Any,
        response_kind: ResponseKind | str,
    ) -> list[Any]:
        return parse_response(
            data,
            response_kind,
            self.config(supplier),  # type: ignore[arg-type]
        )

    def parse_and_map(
        self,
        supplier: str,
        data: Any,
        response_kind: ResponseKind | str,
    ) -> list[dict[str, Any]]:
        """Parse and map decoded data through the configured response pipeline."""
        return parse_and_map_response(
            data,
            response_kind,
            self.config(supplier),  # type: ignore[arg-type]
        )

    def parse_catalog(self, supplier: str, data: Any) -> list[dict[str, Any]]:
        """
        Temporarily parse and map the configured ``catalog`` response.

        This compatibility wrapper may be removed after application code and
        documented examples migrate to :meth:`parse_and_map` and its
        compatibility window ends, in the next explicitly coordinated breaking
        release.
        """
        return parse_catalog_to_own(
            data,
            self.config(supplier),  # type: ignore[arg-type]
        )


__all__ = ["CatLAV", "CatLAVSettings"]
