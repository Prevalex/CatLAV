"""Reference data supplied explicitly to one record-mapping operation."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from types import MappingProxyType
from typing import Any


class MappingContext(Mapping[str, Any]):
    """Read-only resource names for one mapping operation.

    The constructor copies the supplied mapping of names to resources. Adding or
    replacing an entry in the caller's dictionary cannot change this context.
    Resource objects themselves are shared, not copied or recursively frozen;
    callers and mapping functions must treat their contents as read-only.

    Resource names and formats belong to the application. Missing names raise
    ``KeyError``. The context performs no I/O, loading, normalization, or caching.
    ``None`` creates an empty context; other non-mapping inputs raise ``TypeError``.
    """

    __slots__ = ("_resources",)

    def __init__(self, resources: Mapping[str, Any] | None = None) -> None:
        if resources is not None and not isinstance(resources, Mapping):
            raise TypeError("Mapping context resources must be a Mapping or None")
        # Защищаем состав справочников этой обработки, сохраняя сами объекты:
        # дерево или большой справочник не нужно копировать для каждого товара.
        self._resources = MappingProxyType(dict(resources) if resources is not None else {})

    def __getitem__(self, name: str) -> Any:
        return self._resources[name]

    def __iter__(self) -> Iterator[str]:
        return iter(self._resources)

    def __len__(self) -> int:
        return len(self._resources)


MappingFunction = Callable[[Mapping[str, Any], MappingContext], Any]
