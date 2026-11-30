"""Declarative application setup and a supplier-name based facade."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .engine import (
    fetch_and_map_response,
    fetch_and_parse_response,
    fetch_response,
    parse_and_map_response,
    parse_response,
    resolve_request_id,
)
from .registry import SupplierRegistry


@dataclass(frozen=True, slots=True)
class CatLAVSettings:
    """
    Declare the import sources used to build an application's supplier registry.

    `supplier_packages` contains dotted names of parent packages whose immediate
    child packages are discovered. `supplier_modules` contains exact module
    names to import directly. `response_kinds` is the application-wide
    vocabulary accepted in request, parser, and mapping configs. Pass the
    settings to :class:`CatLAV` during application startup. Values are
    immutable and contain no credentials.
    """

    response_kinds: tuple[str, ...] = ()
    supplier_packages: tuple[str, ...] = ()
    supplier_modules: tuple[str, ...] = ()

    def create_registry(self) -> SupplierRegistry:
        """Import configured sources and return a new in-memory registry.

        Packages are processed before exact modules and entries keep their
        configured order within each group.

        Raises:
            SupplierConfigError: If an import source does not expose valid
                supplier configs.
            DuplicateSupplierError: If two sources normalize to the same name.

        Importing modules is the only side effect; no supplier request is made.
        """
        registry = SupplierRegistry(response_kinds=self.response_kinds)
        for package in self.supplier_packages:
            registry.register_package(package)
        for module in self.supplier_modules:
            registry.register_module(module)
        return registry


class CatLAV:
    """
    Provide a supplier-name facade over the generic CatLAV engine.

    Create one instance during application startup from `CatLAVSettings` or an
    explicitly prepared `SupplierRegistry`. Fetch, parse, and mapping methods
    resolve the requested supplier config and delegate to the engine. Creating
    the facade registers configs but does not contact supplier endpoints.

    Args:
        settings: Declarative import sources. Omit when passing ``registry``.
        registry: Already populated registry, useful for explicit setup/tests.

    Raises:
        ValueError: If both ``settings`` and ``registry`` are supplied.
        SupplierConfigError: If settings cannot build a valid registry.

    Construction imports configured modules and stores only in-memory state.
    """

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
        """Return one registered supplier config without copying it.

        Raises:
            SupplierNotFoundError: If ``supplier`` is not registered.

        The returned mapping is the application-owned object in the registry;
        callers should treat it as read-only.
        """
        return self.suppliers[supplier]

    @property
    def response_kinds(self) -> tuple[str, ...]:
        """Return canonical kinds declared by the application registry."""
        return self.suppliers.response_kinds

    def fetch(self, supplier: str, request_id: str, **kwargs: Any) -> Any:
        """Fetch and decode one request for a registered supplier.

        ``kwargs`` are forwarded to :func:`catlav.fetch_response`. The method
        performs its synchronous HTTP/file I/O and propagates
        ``SupplierNotFoundError`` or ``SupplierRequestError`` unchanged.
        """
        return fetch_response(request_id, self.config(supplier), **kwargs)

    def fetch_and_parse(
        self,
        supplier: str,
        request_id: str,
        **kwargs: Any,
    ) -> list[Any]:
        """Fetch, decode, and parse one configured supplier request.

        ``kwargs`` are forwarded to :func:`catlav.fetch_and_parse_response`.
        The method performs synchronous I/O and propagates registry, request,
        and parse errors unchanged.
        """
        return fetch_and_parse_response(
            request_id,
            self.config(supplier),  # type: ignore[arg-type]
            **kwargs,
        )

    def fetch_and_map(
        self,
        supplier: str,
        request_id: str,
        *,
        context: Mapping[str, Any] | None = None,
        **kwargs: Any,
    ) -> list[dict[str, Any]]:
        """Fetch, parse, and map a request through its configured response kind.

        ``kwargs`` are forwarded to :func:`catlav.fetch_and_map_response`.
        The method returns new target dictionaries, performs synchronous I/O,
        and propagates registry/request/parse or mapping-callable errors.
        ``context`` supplies prepared mapping resources separately from transport
        ``variables``; the facade does not load resources automatically.
        """
        return fetch_and_map_response(
            request_id,
            self.config(supplier),  # type: ignore[arg-type]
            context=context,
            **kwargs,
        )

    def resolve_request(
        self,
        supplier: str,
        response_kind: str,
        *,
        request_id: str | None = None,
    ) -> str:
        """Return the sole request ID matching a response kind.

        An explicit ``request_id`` is validated against the kind. The method
        performs no I/O and propagates ``SupplierNotFoundError`` or
        ``SupplierRequestError`` for unknown/ambiguous configuration.
        """
        return resolve_request_id(
            self.config(supplier),
            response_kind,
            request_id=request_id,
        )

    def parse(
        self,
        supplier: str,
        data: Any,
        response_kind: str,
    ) -> list[Any]:
        """Parse already decoded supplier data without performing I/O.

        The method selects ``parsers[response_kind]`` and propagates
        ``SupplierNotFoundError`` or ``SupplierParseError``. Input data is not
        mutated.
        """
        return parse_response(
            data,
            response_kind,
            self.config(supplier),  # type: ignore[arg-type]
        )

    def parse_and_map(
        self,
        supplier: str,
        data: Any,
        response_kind: str,
        *,
        context: Mapping[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Parse and map decoded data through the configured response pipeline.

        Returns newly allocated target dictionaries without I/O or input
        mutation. Registry, parse, conversion, and mapping-callable errors are
        propagated unchanged.

        ``context`` supplies prepared resources to ``mapping(record, context)``;
        omission creates an empty context for this operation.
        """
        return parse_and_map_response(
            data,
            response_kind,
            self.config(supplier),  # type: ignore[arg-type]
            context=context,
        )

__all__ = ["CatLAV", "CatLAVSettings"]
