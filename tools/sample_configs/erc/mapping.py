from __future__ import annotations

from application.supplier_config.common import OwnKey


supplier_to_own = {
    OwnKey.SrcIndex: lambda dic: None,
    OwnKey.Avail: lambda dic: None,
    OwnKey.UahPrice: lambda dic: None,
    OwnKey.PartNum: lambda dic: None,
    OwnKey.Vendor: lambda dic: None,
    OwnKey.PartName: lambda dic: None,
    OwnKey.EAN: lambda dic: None,
    OwnKey.UPC: lambda dic: None,
    OwnKey.ShortUID: lambda dic: None,
    OwnKey.OnStock: lambda dic: None,
    OwnKey.OnTheWay: lambda dic: None,
    OwnKey.Discount: lambda dic: None,
    OwnKey.NetPrice: lambda dic: None,
    OwnKey.NetIsUAH: lambda dic: None,
    OwnKey.DistRate: lambda dic: None,
    OwnKey.RrpPrice: lambda dic: None,
    OwnKey.RrpIsUAH: lambda dic: None,
    OwnKey.RrpCtrl: lambda dic: None,
    OwnKey.WarrTerm: lambda dic: None,
    OwnKey.WarrUnit: lambda dic: None,
    OwnKey.NoMinOrd: lambda dic: None,
    OwnKey.DistName: lambda dic: None,
    OwnKey.DistCode: lambda dic: None,
    OwnKey.WrHouse: lambda dic: None,
    OwnKey.PartURL: lambda dic: None,
    OwnKey.PictUrl: lambda dic: None,
    OwnKey.GroupID: lambda dic: None,
    OwnKey.GroupNam: lambda dic: None,
}
