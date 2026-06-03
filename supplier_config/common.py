from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Callable

from supplier_config.converters import to_any, to_bool, to_float, to_int, to_str


xl_cell_type_text = "General"
xl_cell_type_int = "0"
xl_cell_type_perc = "0.00%"
xl_cell_type_float = "#,##0.00"
xl_cell_type_gen = "General"
xl_cell_type_url = xl_cell_type_gen


class OwnKey(StrEnum):
    SrcIndex = "SrcIndex"
    Avail = "Avail"
    UahPrice = "UahPrice"
    PartNum = "PartNum"
    Vendor = "Vendor"
    PartName = "PartName"
    EAN = "EAN"
    UPC = "UPC"
    ShortUID = "ShortUID"
    OnStock = "OnStock"
    OnTheWay = "OnTheWay"
    Discount = "Discount"
    NetPrice = "NetPrice"
    NetIsUAH = "NetIsUAH"
    DistRate = "DistRate"
    RrpPrice = "RrpPrice"
    RrpIsUAH = "RrpIsUAH"
    RrpCtrl = "RrpCtrl"
    WarrTerm = "WarrTerm"
    WarrUnit = "WarrUnit"
    NoMinOrd = "NoMinOrd"
    DistName = "DistName"
    DistCode = "DistCode"
    WrHouse = "WrHouse"
    PartURL = "PartURL"
    PictUrl = "PictUrl"
    GroupID = "GroupID"
    GroupNam = "GroupNam"


@dataclass(frozen=True, slots=True)
class FieldSpec:
    key: str
    typ: Any
    fun: Callable[[Any], Any] | None
    fmt: str
    txt: str = ""
    opt: bool = False

Entry = FieldSpec

def is_valid_typ(typ: object) -> bool:
    return (
        typ is Any
        or isinstance(typ, type)
        or (
            isinstance(typ, tuple)
            and all(isinstance(t, type) for t in typ)
        )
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

        if key not in entry_fields:
            raise ValueError(
                f"Unknown FieldSpec field for key: {key!r}. "
                f"Available fields: {tuple(entry_fields)}"
            )

        if isinstance(value, str):
            if value not in entry_fields:
                raise ValueError(
                    f"Unknown FieldSpec field for value: {value!r}. "
                    f"Available fields: {tuple(entry_fields)}"
                )

            return {
                getattr(entry, key): getattr(entry, value)
                for entry in self.entries()
            }

        for name in value:
            if name not in entry_fields:
                raise ValueError(
                    f"Unknown FieldSpec field in value tuple: {name!r}. "
                    f"Available fields: {tuple(entry_fields)}"
                )

        return {
            getattr(entry, key): {
                name: getattr(entry, name)
                for name in value
            }
            for entry in self.entries()
        }

    def validate(self):
        for key, entry in self.fields.items():
            self.validate_entry(key, entry)

    @staticmethod
    def validate_entry(field_key: StrEnum, entry: FieldSpec):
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


OWN_FIELDS = {
    OwnKey.SrcIndex: FieldSpec(OwnKey.SrcIndex, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.Avail: FieldSpec(OwnKey.Avail, str, to_str, xl_cell_type_text, "Y/N"),
    OwnKey.UahPrice: FieldSpec(OwnKey.UahPrice, float, to_float, xl_cell_type_float, "Float"),
    OwnKey.PartNum: FieldSpec(OwnKey.PartNum, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.Vendor: FieldSpec(OwnKey.Vendor, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.PartName: FieldSpec(OwnKey.PartName, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.EAN: FieldSpec(OwnKey.EAN, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.UPC: FieldSpec(OwnKey.UPC, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.ShortUID: FieldSpec(OwnKey.ShortUID, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.OnStock: FieldSpec(OwnKey.OnStock, bool, to_bool, xl_cell_type_gen, "Y/N"),
    OwnKey.OnTheWay: FieldSpec(OwnKey.OnTheWay, bool, to_bool, xl_cell_type_gen, "Y/N"),
    OwnKey.Discount: FieldSpec(OwnKey.Discount, bool, to_bool, xl_cell_type_gen, "Y/N"),
    OwnKey.NetPrice: FieldSpec(OwnKey.NetPrice, float, to_float, xl_cell_type_float, "Float"),
    OwnKey.NetIsUAH: FieldSpec(OwnKey.NetIsUAH, bool, to_bool, xl_cell_type_gen, "Y/N"),
    OwnKey.DistRate: FieldSpec(OwnKey.DistRate, float, to_float, xl_cell_type_float, "Float"),
    OwnKey.RrpPrice: FieldSpec(OwnKey.RrpPrice, float, to_float, xl_cell_type_float, "Float"),
    OwnKey.RrpIsUAH: FieldSpec(OwnKey.RrpIsUAH, bool, to_bool, xl_cell_type_gen, "Y/N"),
    OwnKey.RrpCtrl: FieldSpec(OwnKey.RrpCtrl, bool, to_bool, xl_cell_type_gen, "Y/N"),
    OwnKey.WarrTerm: FieldSpec(OwnKey.WarrTerm, int, to_int, xl_cell_type_int, "Float"),
    OwnKey.WarrUnit: FieldSpec(OwnKey.WarrUnit, str, to_str, xl_cell_type_text, "Y/M/D"),
    OwnKey.NoMinOrd: FieldSpec(OwnKey.NoMinOrd, bool, to_bool, xl_cell_type_gen, "Y/N"),
    OwnKey.DistName: FieldSpec(OwnKey.DistName, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.DistCode: FieldSpec(OwnKey.DistCode, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.WrHouse: FieldSpec(OwnKey.WrHouse, str, to_str, xl_cell_type_text, "Text"),
    OwnKey.PartURL: FieldSpec(OwnKey.PartURL, str, to_str, xl_cell_type_url, "url"),
    OwnKey.PictUrl: FieldSpec(OwnKey.PictUrl, str, to_str, xl_cell_type_url, "url"),
    OwnKey.GroupID: FieldSpec(OwnKey.GroupID, list, to_any, xl_cell_type_text, "list[str]"),
    OwnKey.GroupNam: FieldSpec(OwnKey.GroupNam, str, to_str, xl_cell_type_text, "Text"),
}

own_descriptor = ProductDescriptor(OWN_FIELDS)

# Backward-compatible short name.
own = own_descriptor
