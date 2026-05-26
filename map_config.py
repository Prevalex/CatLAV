from collections import namedtuple
from collections.abc import Callable, Hashable
from dataclasses import dataclass, make_dataclass
from pprint import pprint

from alib import add_str, to_any, to_bool, to_float, to_int, to_repr, to_str

xl_cell_type_text = "General"
xl_cell_type_int = "0"
xl_cell_type_perc = "0.00%"
xl_cell_type_float = "#,##0.00"
xl_cell_type_gen = "General"
xl_cell_type_url = xl_cell_type_gen

field_list = ["key", "txt", "typ", "fun", "fmt", "opt"]

Entry = namedtuple("Entry", field_list)

#Props = namedtuple("Props", field_list[1:])

def make_config(cfg_name:str, *entries: Entry):
    dup_set = set()  # set of all keys

    def valid_key(key: Hashable | str) -> Hashable | str:
        if not isinstance(key, Hashable):
            raise TypeError(f"entry key {repr(key)} must be hashable")

        if isinstance(key, str):
            key = key.strip()

        if key == "":
            raise ValueError(f"entry key {repr(key)} cannot be empty")

        if key in dup_set:
            raise ValueError(f"entry key {repr(key)} is already used")

        dup_set.add(key)
        return key

    def valid_typ(typ: type) -> type:
        if not isinstance(typ, type):
            raise TypeError(f"typ {typ.__class__.__name__} must be type")
        return typ

    def valid_fun(fun: Callable) -> Callable:
        if not isinstance(fun, Callable):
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

    def valid_props(entry: Entry) -> Entry:
        if not isinstance(entry, Entry):
            raise TypeError("entry must be an Entry")

        props_dict = entry._asdict()

        props_dict["key"] = valid_fun(entry.key)
        props_dict["fun"] = valid_fun(entry.fun)
        props_dict["typ"] = valid_typ(entry.typ)
        props_dict["fmt"] = valid_fmt(entry.fmt)
        props_dict["opt"] = valid_opt(entry.opt)

        return Entry(**props_dict)

    key_props_dict = {}

    for entry in entries:
        key = entry.key
        key_props_dict[key] = entry

    cfg_class =  make_dataclass(cfg_name, [key for key in key_props_dict])

    return cfg_class(**key_props_dict)


if __name__ == "__main__":

    own = make_config('mti_cfg',
                     Entry("SrcIndex", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("Avail", "Y/N", str, to_str, xl_cell_type_text, False),
                      Entry("UahPrice", "Float", float, to_float, xl_cell_type_float, False),
                      Entry("PartNum", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("Vendor", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("PartName", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("EAN", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("UPC", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("ShortUID", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("OnStock", "Y/N", bool, to_bool, xl_cell_type_gen, False),
                      Entry("OnTheWay", "Y/N", bool, to_bool, xl_cell_type_gen, False),
                      Entry("Discount", "Y/N", bool, to_bool, xl_cell_type_gen, False),
                      Entry("NetPrice", "Float", float, to_float, xl_cell_type_float, False),
                      Entry("NetIsUAH", "Y/N", bool, to_bool, xl_cell_type_gen, False),
                      Entry("DistRate", "Float", float, to_float, xl_cell_type_float, False),
                      Entry("RrpPrice", "Float", float, to_float, xl_cell_type_float, False),
                      Entry("RrpIsUAH", "Y/N", bool, to_bool, xl_cell_type_gen, False),
                      Entry("RrpCtrl", "Y/N", bool, to_bool, xl_cell_type_gen, False),
                      Entry("WarrTerm", "Float", int, to_int, xl_cell_type_int, False),
                      Entry("WarrUnit", "Y/M/D", str, to_str, xl_cell_type_text, False),
                      Entry("NoMinOrd", "Y/N", bool, to_bool, xl_cell_type_gen, False),
                      Entry("DistName", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("DistCode", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("WrHouse", "Text", str, to_str, xl_cell_type_text, False),
                      Entry("PartURL", "url", str, to_str, xl_cell_type_url, False),
                      Entry("PictUrl", "url", str, to_str, xl_cell_type_url, False),
                      # GroupID - при runtime будет списком (путь по id), но хранится как repr(list),
                      # Может быть восстановлен через eval
                      Entry("GroupID", "Text", str, to_any, xl_cell_type_text, False),  # str|list!!
                      Entry("GroupNam", "Text", str, to_str, xl_cell_type_text, False),
                     )
    pprint(own, width=180, sort_dicts=False)

    print("print(f'{own.PartURL}')")
    print(f'{own.PartURL}')

    print(f"{own.PartURL.key}")
