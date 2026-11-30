"""Application-owned schema of normalized catalog records.

Supplier mappings produce dictionaries keyed by :class:`OwnKey`. ``OWN_FIELDS``
is the canonical source for their Python types, converters, and presentation
metadata; CatLAV itself does not prescribe this schema.
"""

from __future__ import annotations

from enum import StrEnum
from types import NoneType

from catlav.converters import to_any, to_bool, to_float, to_int_none, to_str
from catlav.schema import FieldSpec, ProductDescriptor


xl_cell_type_text = "General"
xl_cell_type_int = "0"
xl_cell_type_perc = "0.00%"
xl_cell_type_float = "#,##0.00"
xl_cell_type_gen = "General"
xl_cell_type_url = xl_cell_type_gen


class OwnKey(StrEnum):
    """Name the fields of this application's base catalog record.

    ``DistName``, ``DistCode`` and ``ShortUID`` identify the supplier product;
    ``PartNum``, ``PartName``, ``Vendor``, ``EAN`` and ``UPC`` describe it.
    ``OnStock``, ``OnTheWay``, ``Discount`` and ``Avail`` describe availability.

    ``NetPrice`` is the supplier price and ``RrpPrice`` is the recommended
    retail price. Their ``*IsUAH`` flags describe the source currency;
    ``UahPrice`` and ``DistRate`` are application enrichment fields rather than
    values calculated by CatLAV's generic mapping stage.

    ``WarrTerm``/``WarrUnit`` form the warranty, ``NoMinOrd`` marks products
    exempt from a minimum-order rule, and ``GroupID``/``GroupNam`` carry the
    supplier category path. ``WrHouse`` and ``SrcIndex`` are reserved for
    downstream application context. URL and group-name values may remain
    supplier placeholders unless downstream application enrichment replaces them.

    The mapping pipeline returns these base values as-is; it does not validate
    the result against ``own_descriptor`` or fill enrichment fields.
    """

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


OWN_FIELDS: dict[StrEnum, FieldSpec] = {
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
    OwnKey.WarrTerm: FieldSpec(
        OwnKey.WarrTerm,
        (int, NoneType),
        to_int_none,
        xl_cell_type_int,
        "Warranty term; null means unknown or not applicable",
    ),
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

