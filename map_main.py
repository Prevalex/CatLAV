from collections import namedtuple
from collections.abc import Callable, Hashable
from dataclasses import make_dataclass, dataclass
from pprint import pprint

from alib import add_str, to_any, to_bool, to_float, to_int, to_repr, to_str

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

# attributes validators

def valid_key(key: Hashable | str) -> Hashable | str:
    if not isinstance(key, Hashable):
        raise TypeError(f"entry key {repr(key)} must be hashable")

    if isinstance(key, str):
        key = key.strip()

    if key == "":
        raise ValueError(f"entry key {repr(key)} cannot be empty")
    return key


def valid_txt(txt: str) -> str:
    if not isinstance(txt, str):
        raise TypeError(f"txt {repr(txt)} must be str")
    return txt.strip()


def valid_typ(typ: type) -> type:
    if not isinstance(typ, type):
        raise TypeError(f"typ {typ.__class__.__name__} must be type")
    return typ


def valid_fun(fun: Callable|None) -> Callable|None:
    if fun is None:
        return None
    elif not isinstance(fun, Callable):
        raise TypeError(f"fun {repr(fun)} must be callable")
    return fun


def valid_fmt(fmt: str) -> str:
    if not isinstance(fmt, str):
        raise TypeError(f"fmt {repr(fmt)} must be str")
    return fmt


def valid_opt(opt: bool) -> bool:
    if not isinstance(opt, bool):
        raise TypeError(f"opt {repr(opt)} must be bool")
    return opt


def valid_entry(entry: Entry) -> Entry:
    if not isinstance(entry, Entry):
        raise TypeError("entry must be an Entry")

    entry_dict = entry._asdict()

    entry_dict["key"] = valid_key(entry.key)
    entry_dict["typ"] = valid_typ(entry.typ)
    entry_dict["fun"] = valid_fun(entry.fun)
    entry_dict["fmt"] = valid_fmt(entry.fmt)
    entry_dict["txt"] = valid_txt(entry.txt)
    entry_dict["opt"] = valid_opt(entry.opt)

    return Entry(**entry_dict)


def make_config(cfg_name:str, *entries: Entry):
    dup_set = set()  # set of all keys
    entries_dict = {}

    for entry in entries:
        key = entry.key
        entries_dict[key] = valid_entry(entry)

    cfg_class =  make_dataclass(cfg_name, [key for key in entries_dict], slots=True, frozen=True)
    return cfg_class(**entries_dict)

# Mapping dictionaries: from supplier catalog to own catalog

@dataclass(frozen=True, slots=True)
class OWN:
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

own = OWN()
