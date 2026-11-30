from __future__ import annotations

from catlav_recat_config.catalog_config.schema import OwnKey

from .schema import SupplierKey

def _mapping_required(field_name: str):
    raise NotImplementedError(f"Mapping for {field_name!r} must be implemented")


supplier_to_own = {
    OwnKey.SrcIndex: lambda dic, context: "",  # to be filled by app
    # TODO: mapping requires implementation.
    OwnKey.Avail: (
        lambda record, context: _mapping_required('Avail')
    ),
    # TODO: mapping requires implementation.
    OwnKey.UahPrice: (
        lambda record, context: _mapping_required('UahPrice')
    ),
    # TODO: mapping requires implementation.
    OwnKey.PartNum: (
        lambda record, context: _mapping_required('PartNum')
    ),
    # Справочники уже подготовлены вызывающим кодом. Здесь только поиск имени,
    # без HTTP-запросов и без изменения переданных справочников.
    OwnKey.Vendor: lambda record, context: context["vendors"][
        str(record[SupplierKey.product_manufacturer_id])
    ],
    # TODO: mapping requires implementation.
    OwnKey.PartName: (
        lambda record, context: _mapping_required('PartName')
    ),
    # TODO: mapping requires implementation.
    OwnKey.EAN: (
        lambda record, context: _mapping_required('EAN')
    ),
    # TODO: mapping requires implementation.
    OwnKey.UPC: (
        lambda record, context: _mapping_required('UPC')
    ),
    # TODO: mapping requires implementation.
    OwnKey.ShortUID: (
        lambda record, context: _mapping_required('ShortUID')
    ),
    # TODO: mapping requires implementation.
    OwnKey.OnStock: (
        lambda record, context: _mapping_required('OnStock')
    ),
    # TODO: mapping requires implementation.
    OwnKey.OnTheWay: (
        lambda record, context: _mapping_required('OnTheWay')
    ),
    # TODO: mapping requires implementation.
    OwnKey.Discount: (
        lambda record, context: _mapping_required('Discount')
    ),
    # TODO: mapping requires implementation.
    OwnKey.NetPrice: (
        lambda record, context: _mapping_required('NetPrice')
    ),
    # TODO: mapping requires implementation.
    OwnKey.NetIsUAH: (
        lambda record, context: _mapping_required('NetIsUAH')
    ),
    # TODO: mapping requires implementation.
    OwnKey.DistRate: (
        lambda record, context: _mapping_required('DistRate')
    ),
    # TODO: mapping requires implementation.
    OwnKey.RrpPrice: (
        lambda record, context: _mapping_required('RrpPrice')
    ),
    # TODO: mapping requires implementation.
    OwnKey.RrpIsUAH: (
        lambda record, context: _mapping_required('RrpIsUAH')
    ),
    # TODO: mapping requires implementation.
    OwnKey.RrpCtrl: (
        lambda record, context: _mapping_required('RrpCtrl')
    ),
    # TODO: mapping requires implementation.
    OwnKey.WarrTerm: (
        lambda record, context: _mapping_required('WarrTerm')
    ),
    # TODO: mapping requires implementation.
    OwnKey.WarrUnit: (
        lambda record, context: _mapping_required('WarrUnit')
    ),
    # TODO: mapping requires implementation.
    OwnKey.NoMinOrd: (
        lambda record, context: _mapping_required('NoMinOrd')
    ),
    # TODO: mapping requires implementation.
    OwnKey.DistName: (
        lambda record, context: _mapping_required('DistName')
    ),
    # TODO: mapping requires implementation.
    OwnKey.DistCode: (
        lambda record, context: _mapping_required('DistCode')
    ),
    # TODO: mapping requires implementation.
    OwnKey.WrHouse: (
        lambda record, context: _mapping_required('WrHouse')
    ),
    # TODO: mapping requires implementation.
    OwnKey.PartURL: (
        lambda record, context: _mapping_required('PartURL')
    ),
    # TODO: mapping requires implementation.
    OwnKey.PictUrl: (
        lambda record, context: _mapping_required('PictUrl')
    ),
    # Путь вычисляется один раз при подготовке context. Карточка получает свой
    # список ID; его изменение не затронет другие товары той же категории.
    OwnKey.GroupID: lambda record, context: list(
        context["category_paths"][str(record[SupplierKey.category_id])]["ids"]
    ),
    # GroupNam пока остаётся строкой по действующему контракту own-схемы.
    OwnKey.GroupNam: lambda record, context: " / ".join(
        context["category_paths"][str(record[SupplierKey.category_id])]["names"]
    ),
}
