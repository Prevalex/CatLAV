"""Discovery and registration of application-owned supplier configurations."""

from __future__ import annotations

import pkgutil
from collections.abc import Iterator, Mapping
from importlib import import_module
from types import ModuleType
from typing import Any


SupplierConfig = Mapping[str, Any]


class SupplierConfigError(ValueError):
    """A supplier module does not expose a usable configuration."""


class DuplicateSupplierError(SupplierConfigError):
    """Two configuration sources use the same supplier name."""


class SupplierNotFoundError(KeyError):
    """A requested supplier is not registered."""


class SupplierRegistry(Mapping[str, SupplierConfig]):
    """A read-only-style mapping populated from application config packages."""

    def __init__(self) -> None:
        self._configs: dict[str, SupplierConfig] = {}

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

    def register(
        self,
        config: SupplierConfig,
        *,
        name: str | None = None,
    ) -> SupplierRegistry:
        if not isinstance(config, Mapping):
            raise SupplierConfigError("supplier_config must be a Mapping")

        supplier_name = name or config.get("name")
        if not isinstance(supplier_name, str) or not supplier_name.strip():
            raise SupplierConfigError("supplier_config must define a non-empty string 'name'")
        supplier_name = supplier_name.strip().lower()

        if supplier_name in self._configs:
            raise DuplicateSupplierError(f"Supplier {supplier_name!r} is already registered.")
        self._configs[supplier_name] = config
        return self

    def register_module(self, module: str | ModuleType) -> SupplierRegistry:
        loaded = import_module(module) if isinstance(module, str) else module
        config = getattr(loaded, "supplier_config", None)
        if config is None:
            raise SupplierConfigError(
                f"Module {loaded.__name__!r} does not export supplier_config."
            )
        return self.register(config)

    def register_package(self, package: str | ModuleType) -> SupplierRegistry:
        """Discover immediate child packages that export ``supplier_config``."""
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

