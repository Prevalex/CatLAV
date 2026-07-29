"""Discovery and registration of application-owned supplier configurations."""

from __future__ import annotations

import pkgutil
from collections.abc import Iterable, Iterator, Mapping
from importlib import import_module
from types import ModuleType
from typing import Any

from .kinds import normalize_response_kind


SupplierConfig = Mapping[str, Any]


class SupplierConfigError(ValueError):
    """A registration source does not expose a usable supplier configuration."""


class DuplicateSupplierError(SupplierConfigError):
    """Two configuration sources normalize to the same supplier name."""


class SupplierNotFoundError(KeyError):
    """A requested normalized supplier name is absent from the registry."""


class SupplierRegistry(Mapping[str, SupplierConfig]):
    """Store application-owned supplier configs in an in-memory mapping.

    Args:
        response_kinds: Canonical semantic names declared by the application.

    Names are stripped and normalized to lowercase at registration. The
    ``Mapping`` interface exposes lookup/iteration while mutation is restricted
    to explicit register methods. Registration validates all request, parser,
    and mapping kinds against the declared vocabulary. The registry does not
    copy configs, load credentials, contact suppliers, or persist state.
    """

    def __init__(self, *, response_kinds: Iterable[str] = ()) -> None:
        if isinstance(response_kinds, str):
            raise SupplierConfigError(
                "response_kinds должен быть iterable имён, а не одной строкой."
            )
        normalized_kinds: list[str] = []
        for value in response_kinds:
            try:
                normalized = normalize_response_kind(value)
            except ValueError as exc:
                raise SupplierConfigError(
                    f"Некорректный application response kind {value!r}: {exc}"
                ) from exc
            if value != normalized:
                raise SupplierConfigError(
                    f"Application response kind {value!r} должен быть записан "
                    f"в canonical form {normalized!r}."
                )
            if normalized in normalized_kinds:
                raise SupplierConfigError(
                    f"Application response kind {normalized!r} объявлен повторно."
                )
            normalized_kinds.append(normalized)

        self._configs: dict[str, SupplierConfig] = {}
        self._response_kinds = tuple(normalized_kinds)
        self._response_kind_set = frozenset(normalized_kinds)

    @property
    def response_kinds(self) -> tuple[str, ...]:
        """Return application-declared canonical kind names in declaration order."""
        return self._response_kinds

    def __getitem__(self, name: str) -> SupplierConfig:
        try:
            return self._configs[name]
        except KeyError as exc:
            available = ", ".join(self._configs) or "<none>"
            raise SupplierNotFoundError(
                f"Supplier {name!r} is not registered. Available: {available}."
            ) from exc

    def __iter__(self) -> Iterator[str]:
        return iter(self._configs)

    def __len__(self) -> int:
        return len(self._configs)

    def _validate_response_kind(self, value: Any, *, location: str) -> None:
        try:
            normalized = normalize_response_kind(value)
        except ValueError as exc:
            raise SupplierConfigError(
                f"{location}: некорректный response_kind {value!r}: {exc}"
            ) from exc

        if value != normalized:
            raise SupplierConfigError(
                f"{location}: response kind {value!r} должен быть записан "
                f"в canonical form {normalized!r}."
            )
        if normalized not in self._response_kind_set:
            declared = ", ".join(self._response_kinds) or "<none>"
            raise SupplierConfigError(
                f"{location}: response kind {normalized!r} не объявлен "
                f"приложением. Объявлены: {declared}."
            )

    def _validate_config_response_kinds(
        self,
        config: SupplierConfig,
        *,
        supplier_name: str,
    ) -> None:
        requests = config.get("requests")
        if requests is not None:
            if not isinstance(requests, Mapping):
                raise SupplierConfigError(
                    f"{supplier_name}: requests должен быть Mapping."
                )
            for request_id, rule in requests.items():
                if not isinstance(rule, Mapping):
                    raise SupplierConfigError(
                        f"{supplier_name}: request {request_id!r} должен быть Mapping."
                    )
                if "response_kind" not in rule:
                    raise SupplierConfigError(
                        f"{supplier_name}: request {request_id!r} "
                        "не определяет response_kind."
                    )
                self._validate_response_kind(
                    rule["response_kind"],
                    location=f"{supplier_name}: request {request_id!r}",
                )

        for section_name in ("parsers", "mappings"):
            section = config.get(section_name)
            if section is None:
                continue
            if not isinstance(section, Mapping):
                raise SupplierConfigError(
                    f"{supplier_name}: {section_name} должен быть Mapping."
                )
            for response_kind in section:
                self._validate_response_kind(
                    response_kind,
                    location=f"{supplier_name}: {section_name}",
                )

    def register(
        self,
        config: SupplierConfig,
        *,
        name: str | None = None,
    ) -> SupplierRegistry:
        """Register a config under its normalized supplier name.

        Args:
            config: Application-owned mapping. It must contain a non-empty
                string ``name`` unless the explicit ``name`` argument is used.
            name: Optional registration-name override.

        Returns:
            This registry, allowing deliberate chained registration.

        Raises:
            SupplierConfigError: If config or its effective name is invalid.
            DuplicateSupplierError: If the normalized name already exists.

        Request/parser/mapping kinds are checked against ``response_kinds``.
        The original config object is retained without copying.
        """
        if not isinstance(config, Mapping):
            raise SupplierConfigError("supplier_config must be a Mapping")

        supplier_name = name or config.get("name")
        if not isinstance(supplier_name, str) or not supplier_name.strip():
            raise SupplierConfigError("supplier_config must define a non-empty string 'name'")
        supplier_name = supplier_name.strip().lower()

        if supplier_name in self._configs:
            raise DuplicateSupplierError(f"Supplier {supplier_name!r} is already registered.")
        self._validate_config_response_kinds(
            config,
            supplier_name=supplier_name,
        )
        self._configs[supplier_name] = config
        return self

    def register_module(self, module: str | ModuleType) -> SupplierRegistry:
        """Import one exact module and register its ``supplier_config`` export.

        Args:
            module: Dotted import name or an already imported module.

        Returns:
            This registry.

        Raises:
            ImportError: If a dotted module cannot be imported.
            SupplierConfigError: If the module has no usable export.
            DuplicateSupplierError: If its supplier name is already registered.

        Importing application code is the only side effect beyond in-memory
        registration.
        """
        loaded = import_module(module) if isinstance(module, str) else module
        config = getattr(loaded, "supplier_config", None)
        if config is None:
            raise SupplierConfigError(
                f"Module {loaded.__name__!r} does not export supplier_config."
            )
        return self.register(config)

    def register_package(self, package: str | ModuleType) -> SupplierRegistry:
        """Discover and register config exports from immediate child packages.

        Args:
            package: Dotted import name or imported parent package.

        Returns:
            This registry after all discovered config packages are registered.

        Raises:
            ImportError: If the parent or a discovered child cannot be imported.
            SupplierConfigError: If the value is not a package or no immediate
                child package exports ``supplier_config``.
            DuplicateSupplierError: If a discovered name is already registered.

        Discovery is non-recursive, ignores child modules that are not packages,
        imports children in sorted-name order, and performs no supplier I/O.
        """
        loaded = import_module(package) if isinstance(package, str) else package
        package_path = getattr(loaded, "__path__", None)
        if package_path is None:
            raise SupplierConfigError(f"{loaded.__name__!r} is not a package.")

        modules = sorted(
            pkgutil.iter_modules(package_path, prefix=f"{loaded.__name__}."),
            key=lambda item: item.name,
        )
        found = 0
        for module_info in modules:
            if not module_info.ispkg:
                continue
            module = import_module(module_info.name)
            if hasattr(module, "supplier_config"):
                self.register_module(module)
                found += 1

        if not found:
            raise SupplierConfigError(
                f"Package {loaded.__name__!r} contains no supplier config packages."
            )
        return self


__all__ = [
    "DuplicateSupplierError",
    "SupplierConfig",
    "SupplierConfigError",
    "SupplierNotFoundError",
    "SupplierRegistry",
]
