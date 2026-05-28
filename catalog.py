from typing import Any
from collections import namedtuple
from dataclasses import dataclass, fields

from alib import to_any, to_bool, to_float, to_int, to_str

xl_cell_type_text = "General"
xl_cell_type_int = "0"
xl_cell_type_perc = "0.00%"
xl_cell_type_float = "#,##0.00"
xl_cell_type_gen = "General"
xl_cell_type_url = xl_cell_type_gen

# Attributes for each entry in dictionary of product description
KEY = "key" #  Key
TYP = "typ" #  type
FUN = "fun" #  Type cast Function
FMT = "fmt" #  Excel format
TXT = "txt" #  Comment
OPT = "opt" #  is it optional - can they be absent from dictionaries of descriptions of some products

field_list = [KEY, TYP, FUN, FMT, TXT, OPT]

#Entry = namedtuple("Entry", field_list)
Entry = namedtuple("Entry", ["key", "typ", "fun", "fmt", "txt", "opt"])

@dataclass(frozen=True, slots=True)
class ProductDescriptor:
    def __post_init__(self):
        self.validate()

    def entries(self):
        for field in fields(self):
            yield getattr(self, field.name)

    def dict_view(
        self,
        key: str = "key",
        value: str | tuple[str, ...] = "fun",
    ) -> dict[Any, Any]:
        entry_fields = Entry._fields

        if key not in entry_fields:
            raise ValueError(
                f"Unknown Entry field for key: {key!r}. "
                f"Available fields: {entry_fields}"
            )

        if isinstance(value, str):
            if value not in entry_fields:
                raise ValueError(
                    f"Unknown Entry field for value: {value!r}. "
                    f"Available fields: {entry_fields}"
                )

            return {
                getattr(entry, key): getattr(entry, value)
                for entry in self.entries()
            }

        for name in value:
            if name not in entry_fields:
                raise ValueError(
                    f"Unknown Entry field in value tuple: {name!r}. "
                    f"Available fields: {entry_fields}"
                )

        return {
            getattr(entry, key): {
                name: getattr(entry, name)
                for name in value
            }
            for entry in self.entries()
        }

    def validate(self):
        for field in fields(self):
            entry = getattr(self, field.name)
            self.validate_entry(field.name, entry)

    @staticmethod
    def validate_entry(field_name: str, entry: Entry):
        if not isinstance(entry, Entry):
            raise TypeError(f"{field_name}: must be Entry")

        if entry.key != field_name:
            raise ValueError(
                f"{field_name}: Entry.key must match field name"
            )

        if not isinstance(entry.typ, type):
            raise TypeError(f"{field_name}: typ must be type")

        if not (callable(entry.fun) or entry.fun is None):
            raise TypeError(f"{field_name}: fun must be callable or None")

        if not isinstance(entry.txt, str):
            raise TypeError(f"{field_name}: txt must be str")

        if not isinstance(entry.opt, bool):
            raise TypeError(f"{field_name}: opt must be bool")

# Mapping dictionaries: from supplier catalog to own catalog
@dataclass(frozen=True, slots=True)
class OWN(ProductDescriptor):
    SrcIndex:Entry = Entry("SrcIndex", str, to_str, xl_cell_type_text, "Text", False)
    Avail:Entry = Entry("Avail", str, to_str, xl_cell_type_text, "Y/N", False)
    UahPrice:Entry = Entry("UahPrice", float, to_float, xl_cell_type_float, "Float", False)
    PartNum:Entry = Entry("PartNum", str, to_str, xl_cell_type_text, "Text", False)
    Vendor:Entry = Entry("Vendor", str, to_str, xl_cell_type_text, "Text", False)
    PartName:Entry = Entry("PartName", str, to_str, xl_cell_type_text, "Text", False)
    EAN:Entry = Entry("EAN", str, to_str, xl_cell_type_text, "Text", False)
    UPC:Entry = Entry("UPC", str, to_str, xl_cell_type_text, "Text", False)
    ShortUID:Entry = Entry("ShortUID", str, to_str, xl_cell_type_text, "Text", False)
    OnStock:Entry = Entry("OnStock", bool, to_bool, xl_cell_type_gen, "Y/N", False)
    OnTheWay:Entry = Entry("OnTheWay", bool, to_bool, xl_cell_type_gen, "Y/N", False)
    Discount:Entry = Entry("Discount", bool, to_bool, xl_cell_type_gen, "Y/N", False)
    NetPrice:Entry = Entry("NetPrice", float, to_float, xl_cell_type_float, "Float", False)
    NetIsUAH:Entry = Entry("NetIsUAH", bool, to_bool, xl_cell_type_gen, "Y/N", False)
    DistRate:Entry = Entry("DistRate", float, to_float, xl_cell_type_float, "Float", False)
    RrpPrice:Entry = Entry("RrpPrice", float, to_float, xl_cell_type_float, "Float", False)
    RrpIsUAH:Entry = Entry("RrpIsUAH", bool, to_bool, xl_cell_type_gen, "Y/N", False)
    RrpCtrl:Entry = Entry("RrpCtrl", bool, to_bool, xl_cell_type_gen, "Y/N", False)
    WarrTerm:Entry = Entry("WarrTerm", int, to_int, xl_cell_type_int, "Float", False)
    WarrUnit:Entry = Entry("WarrUnit", str, to_str, xl_cell_type_text, "Y/M/D", False)
    NoMinOrd:Entry = Entry("NoMinOrd", bool, to_bool, xl_cell_type_gen, "Y/N", False)
    DistName:Entry = Entry("DistName", str, to_str, xl_cell_type_text, "Text", False)
    DistCode:Entry = Entry("DistCode", str, to_str, xl_cell_type_text, "Text", False)
    WrHouse:Entry = Entry("WrHouse", str, to_str, xl_cell_type_text, "Text", False)
    PartURL:Entry = Entry("PartURL", str, to_str, xl_cell_type_url, "url", False)
    PictUrl:Entry = Entry("PictUrl", str, to_str, xl_cell_type_url, "url", False)
    # GroupID - при runtime будет списком (путь по id), но хранится как repr(list),
    # Может быть восстановлен через eval
    GroupID:Entry = Entry("GroupID", str, to_any, xl_cell_type_text, "Text", False)  # str|list!!
    GroupNam:Entry = Entry("GroupNam", str, to_str, xl_cell_type_text, "Text", False)

own=OWN()