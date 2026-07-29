"""Reusable field descriptors for data-driven supplier configurations."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Callable


@dataclass(frozen=True, slots=True)
class FieldSpec:
    """Describe one supplier field and its conversion metadata.

    Args:
        key: Source-record key; it must equal the descriptor dictionary key.
        typ: Expected Python type metadata used for schema validation.
        fun: Optional callable that converts the source value before mapping.
        fmt: Application-defined presentation/storage format label.
        txt: Optional human-readable description.
        opt: Whether the application considers the field optional.

    The value is immutable. CatLAV's mapping pipeline currently consumes
    ``key`` and ``fun``; the remaining metadata is available to applications.
    """

    key: str
    typ: Any
    fun: Callable[[Any], Any] | None
    fmt: str
    txt: str = ""
    opt: bool = False


# Compatibility with the name used by early CatLAV configs.
Entry = FieldSpec


def is_valid_typ(typ: object) -> bool:
    """Return whether field type metadata is ``Any``, a type, or type tuple."""
    return (
        typ is Any
        or isinstance(typ, type)
        or (isinstance(typ, tuple) and all(isinstance(item, type) for item in typ))
    )


class ProductDescriptor:
    """Validate and expose conversion metadata for supplier record fields.

    Args:
        fields: Mapping from application ``StrEnum`` keys to matching
            :class:`FieldSpec` values.

    Raises:
        TypeError: If an entry or its type/converter/metadata has an invalid
            runtime type.
        ValueError: If a ``FieldSpec.key`` does not match its mapping key.

    Construction validates immediately and retains the provided dictionary.
    Callers should treat it as immutable after construction.
    """

    def __init__(self, fields: dict[StrEnum, FieldSpec]):
        self.fields = fields
        self.validate()

    def entries(self):
        """Return a dynamic view of descriptor entries in mapping order."""
        return self.fields.values()

    def dict_view(
        self,
        key: str = "key",
        value: str | tuple[str, ...] = "fun",
    ) -> dict[Any, Any]:
        """Project selected :class:`FieldSpec` attributes into a dictionary.

        Args:
            key: FieldSpec attribute used as each output key.
            value: One attribute used as the output value, or several
                attributes returned as a nested dictionary.

        Returns:
            A new dictionary preserving descriptor field order.

        Raises:
            ValueError: If ``key`` or any requested value attribute is unknown.

        The descriptor and entries are not mutated.
        """
        entry_fields = FieldSpec.__dataclass_fields__
        names = (value,) if isinstance(value, str) else value

        if key not in entry_fields:
            raise ValueError(
                f"Unknown FieldSpec field for key: {key!r}. "
                f"Available fields: {tuple(entry_fields)}"
            )
        for name in names:
            if name not in entry_fields:
                raise ValueError(
                    f"Unknown FieldSpec field for value: {name!r}. "
                    f"Available fields: {tuple(entry_fields)}"
                )

        if isinstance(value, str):
            return {
                getattr(entry, key): getattr(entry, value)
                for entry in self.entries()
            }
        return {
            getattr(entry, key): {
                name: getattr(entry, name)
                for name in value
            }
            for entry in self.entries()
        }

    def validate(self) -> None:
        """Validate every descriptor entry in place without changing it.

        Raises:
            TypeError: If an entry or its metadata has an invalid runtime type.
            ValueError: If an entry key does not match its descriptor key.
        """
        for key, entry in self.fields.items():
            self.validate_entry(key, entry)

    @staticmethod
    def validate_entry(field_key: StrEnum, entry: FieldSpec) -> None:
        """Validate one descriptor entry against its mapping key.

        Raises:
            TypeError: If ``entry`` or its type/converter/metadata is invalid.
            ValueError: If ``entry.key`` differs from ``field_key``.
        """
        if not isinstance(entry, FieldSpec):
            raise TypeError(f"{field_key}: must be FieldSpec")
        if entry.key != field_key:
            raise ValueError(f"{field_key}: FieldSpec.key must match descriptor key")
        if not is_valid_typ(entry.typ):
            raise TypeError(f"{field_key}: typ must be type or Any")
        if not (callable(entry.fun) or entry.fun is None):
            raise TypeError(f"{field_key}: fun must be callable or None")
        if not isinstance(entry.fmt, str):
            raise TypeError(f"{field_key}: fmt must be str")
        if not isinstance(entry.txt, str):
            raise TypeError(f"{field_key}: txt must be str")
        if not isinstance(entry.opt, bool):
            raise TypeError(f"{field_key}: opt must be bool")


__all__ = ["Entry", "FieldSpec", "ProductDescriptor", "is_valid_typ"]
