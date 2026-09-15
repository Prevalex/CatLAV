from __future__ import annotations

from catlav.converters import to_bool

from catlav_recat_config.catalog_config.schema import OwnKey


def _mapping_required(field_name: str):
    raise NotImplementedError(f"Mapping for {field_name!r} must be implemented")


supplier_to_own = {
    OwnKey.SrcIndex: lambda dic: "",  # to be filled by app
    # TODO: mapping requires implementation.
    OwnKey.Avail: (
        lambda record: _mapping_required('Avail')
    ),
    # TODO: mapping requires implementation.
    OwnKey.UahPrice: (
        lambda record: _mapping_required('UahPrice')
    ),
    # TODO: mapping requires implementation.
    OwnKey.PartNum: (
        lambda record: _mapping_required('PartNum')
    ),
    # TODO: mapping requires implementation.
    OwnKey.Vendor: (
        lambda record: _mapping_required('Vendor')
    ),
    # TODO: mapping requires implementation.
    OwnKey.PartName: (
        lambda record: _mapping_required('PartName')
    ),
    # TODO: mapping requires implementation.
    OwnKey.EAN: (
        lambda record: _mapping_required('EAN')
    ),
    # TODO: mapping requires implementation.
    OwnKey.UPC: (
        lambda record: _mapping_required('UPC')
    ),
    # TODO: mapping requires implementation.
    OwnKey.ShortUID: (
        lambda record: _mapping_required('ShortUID')
    ),
    # TODO: mapping requires implementation.
    OwnKey.OnStock: (
        lambda record: _mapping_required('OnStock')
    ),
    # TODO: mapping requires implementation.
    OwnKey.OnTheWay: (
        lambda record: _mapping_required('OnTheWay')
    ),
    # TODO: mapping requires implementation.
    OwnKey.Discount: (
        lambda record: _mapping_required('Discount')
    ),
    # TODO: mapping requires implementation.
    OwnKey.NetPrice: (
        lambda record: _mapping_required('NetPrice')
    ),
    # TODO: mapping requires implementation.
    OwnKey.NetIsUAH: (
        lambda record: _mapping_required('NetIsUAH')
    ),
    # TODO: mapping requires implementation.
    OwnKey.DistRate: (
        lambda record: _mapping_required('DistRate')
    ),
    # TODO: mapping requires implementation.
    OwnKey.RrpPrice: (
        lambda record: _mapping_required('RrpPrice')
    ),
    # TODO: mapping requires implementation.
    OwnKey.RrpIsUAH: (
        lambda record: _mapping_required('RrpIsUAH')
    ),
    # TODO: mapping requires implementation.
    OwnKey.RrpCtrl: (
        lambda record: _mapping_required('RrpCtrl')
    ),
    # TODO: mapping requires implementation.
    OwnKey.WarrTerm: (
        lambda record: _mapping_required('WarrTerm')
    ),
    # TODO: mapping requires implementation.
    OwnKey.WarrUnit: (
        lambda record: _mapping_required('WarrUnit')
    ),
    # TODO: mapping requires implementation.
    OwnKey.NoMinOrd: (
        lambda record: _mapping_required('NoMinOrd')
    ),
    # TODO: mapping requires implementation.
    OwnKey.DistName: (
        lambda record: _mapping_required('DistName')
    ),
    # TODO: mapping requires implementation.
    OwnKey.DistCode: (
        lambda record: _mapping_required('DistCode')
    ),
    # TODO: mapping requires implementation.
    OwnKey.WrHouse: (
        lambda record: _mapping_required('WrHouse')
    ),
    # TODO: mapping requires implementation.
    OwnKey.PartURL: (
        lambda record: _mapping_required('PartURL')
    ),
    # TODO: mapping requires implementation.
    OwnKey.PictUrl: (
        lambda record: _mapping_required('PictUrl')
    ),
    # TODO: mapping requires implementation.
    OwnKey.GroupID: (
        lambda record: _mapping_required('GroupID')
    ),
    # TODO: mapping requires implementation.
    OwnKey.GroupNam: (
        lambda record: _mapping_required('GroupNam')
    ),
}

