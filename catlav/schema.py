"""Reusable field descriptors for data-driven supplier configurations."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Callable


@dataclass(frozen=True, slots=True)
class FieldSpec:
    key: str
    typ: Any
    fun: Callable[[Any], Any] | None
    fmt: str
    txt: str = ""
    opt: bool = False


# Compatibility with the name used by early CatLAV configs.
Entry = FieldSpec


def is_valid_typ(typ: object) -> bool:
    return (
        typ is Any
        or isinstance(typ, type)
        or (isinstance(typ, tuple) and all(isinstance(item, type) for item in typ))
    )


class ProductDescriptor:
    def __init__(self, fields: dict[StrEnum, FieldSpec]):
        self.fields = fields
        self.validate()

    def entries(self):
        return self.fields.values()

    def dict_view(
        self,
        key: str = "key",
        value: str | tuple[str, ...] = "fun",
    ) -> dict[Any, Any]:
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
        for key, entry in self.fields.items():
            self.validate_entry(key, entry)

    @staticmethod
    def validate_entry(field_key: StrEnum, entry: FieldSpec) -> None:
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

