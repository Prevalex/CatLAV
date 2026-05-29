from __future__ import annotations

import sys
from enum import StrEnum
from typing import Any
from pprint import pprint
pprint(sys.path, sort_dicts=False)

from alib import match_dict_by_key_value, safe_url
from helpers import _str, gen_part_uid, is_ean, is_upc

from .common import (
    FieldSpec,
    OwnKey,
    ProductDescriptor,
    to_bool,
    to_float,
    to_int,
    to_str,
    xl_cell_type_float,
    xl_cell_type_gen,
    xl_cell_type_int,
    xl_cell_type_text,
)

class MtiKey(StrEnum):
    esd_return_type = "esd_return_type"
    variants = "variants"
    productgroup_id = "productgroup_id"
    mticode = "mticode"
    idsupplier = "idsupplier"
    model = "model"
    prodname = "prodname"
    prodname_invoice = "prodname_invoice"
    partnum = "partnum"
    partno = "partno"
    brand = "brand"
    reserved = "reserved"
    guarantee = "guarantee"
    price_usd = "price_usd"
    price_uah = "price_uah"
    price_uah_fdp = "price_uah_fdp"
    price_uah_order = "price_uah_order"
    purchase = "purchase"
    rrp = "rrp"
    rrp_control = "rrp_control"
    tnved = "tnved"
    barcode = "barcode"
    country = "country"
    store = "store"
    nds = "nds"
    length = "length"
    width = "width"
    height = "height"
    weight = "weight"
    volume = "volume"

MTI_FIELDS = {
    MtiKey.esd_return_type: FieldSpec(MtiKey.esd_return_type, Any, None, xl_cell_type_gen),      # None
    MtiKey.variants: FieldSpec(MtiKey.variants, str, to_str, xl_cell_type_gen),                  # None|str
    MtiKey.productgroup_id: FieldSpec(MtiKey.productgroup_id, str, to_str, xl_cell_type_gen),    # '1421'
    MtiKey.mticode: FieldSpec(MtiKey.mticode, str, to_str, xl_cell_type_gen),                    # '3036693'
    MtiKey.idsupplier: FieldSpec(MtiKey.idsupplier, str, to_str, xl_cell_type_gen),              # '3036693'
    MtiKey.model: FieldSpec(MtiKey.model, str, to_str, xl_cell_type_gen),                        # '3D VR Glasses EMV300'
    MtiKey.prodname: FieldSpec(MtiKey.prodname, str, to_str, xl_cell_type_gen),                  # 'окуляри віртуальної реальності3D VR для смартфонів  3.5-6" 3D VR Glasses EMV300'
    MtiKey.prodname_invoice: FieldSpec(MtiKey.prodname_invoice, str, to_str, xl_cell_type_gen),  # 'окуляри віртуальної реальності3D VR для смартфонів  3.5-6"'
    MtiKey.partnum: FieldSpec(MtiKey.partnum, str, to_str, xl_cell_type_gen),                    # 'EMV300'
    MtiKey.partno: FieldSpec(MtiKey.partno, str, to_str, xl_cell_type_gen),                      # 'EMV300'
    MtiKey.brand: FieldSpec(MtiKey.brand, str, to_str, xl_cell_type_gen),                        # 'ESPERANZA'
    MtiKey.reserved: FieldSpec(MtiKey.reserved, int, to_str, xl_cell_type_gen),                  # '0':str
    MtiKey.guarantee: FieldSpec(MtiKey.guarantee, int, to_int, xl_cell_type_int),                # '12'
    MtiKey.price_usd: FieldSpec(MtiKey.price_usd, Any, None, xl_cell_type_gen),                  # None|float?
    MtiKey.price_uah: FieldSpec(MtiKey.price_uah, float, to_float, xl_cell_type_float),          # '279.20'
    MtiKey.price_uah_fdp: FieldSpec(MtiKey.price_uah_fdp, float, to_float, xl_cell_type_float),  # '279.20'
    MtiKey.price_uah_order: FieldSpec(MtiKey.price_uah_order, float, to_float, xl_cell_type_float),  # '279.20'
    MtiKey.purchase: FieldSpec(MtiKey.purchase, str, to_str, xl_cell_type_gen),                  # 'FOB'
    MtiKey.rrp: FieldSpec(MtiKey.rrp, float, to_float, xl_cell_type_float),                      # '349.00'
    MtiKey.rrp_control: FieldSpec(MtiKey.rrp_control, bool, to_bool, xl_cell_type_gen),          # 'Y'
    MtiKey.tnved: FieldSpec(MtiKey.tnved, str, to_str, xl_cell_type_gen),                        # '9004901000'
    MtiKey.barcode: FieldSpec(MtiKey.barcode, str, to_str, xl_cell_type_gen),                    # '5901299926406'
    MtiKey.country: FieldSpec(MtiKey.country, str, to_str, xl_cell_type_gen),                    # 'China'
    MtiKey.store: FieldSpec(MtiKey.store, str, to_str, xl_cell_type_gen),                        # '6'
    MtiKey.nds: FieldSpec(MtiKey.nds, float, to_float, xl_cell_type_float),                      # '20'
    MtiKey.length: FieldSpec(MtiKey.length, float, to_float, xl_cell_type_float),                # '0'
    MtiKey.width: FieldSpec(MtiKey.width, float, to_float, xl_cell_type_float),                  # '0'
    MtiKey.height: FieldSpec(MtiKey.height, float, to_float, xl_cell_type_float),                # '0'
    MtiKey.weight: FieldSpec(MtiKey.weight, float, to_float, xl_cell_type_float),                # '0'
    MtiKey.volume: FieldSpec(MtiKey.volume, float, to_float, xl_cell_type_float),                # '0'
    }

mti_descriptor = ProductDescriptor(MTI_FIELDS)

mti_to_own = {
    aca_part_disti: lambda dic: MTIW300.dis_mark,
    aca_part_disti_code: lambda dic: dic[mti_cat_mticode].strip(),
    aca_part_uid: lambda dic: gen_part_uid(dic[mti_cat_mticode],dic[mti_cat_variants]),
    aca_part_ean: lambda dic: dic[mti_cat_barcode] if is_ean(dic[mti_cat_barcode]) else "",
    aca_part_upc: lambda dic: dic[mti_cat_barcode] if is_upc(dic[mti_cat_barcode]) else "",
    aca_part_on_stock: lambda dic: True if (dic[mti_cat_store] != '0') else False,
    aca_part_number: lambda dic: dic[mti_cat_partnum].strip().upper() if dic[mti_cat_partnum] else
    dic[mti_cat_model].strip().upper() if dic[mti_cat_model] else
    dic[mti_cat_prodname_invoice],
    #aca_part_pzm_id: lambda dic: '',

    aca_part_name: lambda dic: _mti_n(_str(dic[mti_cat_prodname])) if dic[mti_cat_productgroup_id] == _mti_notebook_cat
    else _str(dic[mti_cat_prodname]),

    aca_part_vendor: lambda dic: dic[mti_cat_brand].strip(), #.split(maxsplit=1)[0],
    aca_part_net: lambda dic: float(dic[mti_cat_price_uah_order]),
    aca_part_uah: lambda dic: None, # заполняется позже
    aca_part_net_is_uah: lambda dic: True,
    aca_part_rrp: lambda dic: float(dic[mti_cat_rrp]),
    aca_part_rrp_is_uah: lambda dic: True,
    aca_part_rrp_control: lambda dic: to_bool(dic[mti_cat_rrp_control]),
    aca_part_warranty: lambda dic: dic[mti_cat_guarantee],
    aca_part_warranty_unit: lambda dic: 'M',
    aca_part_on_approach: lambda dic: False,
    aca_part_discounted: lambda dic: True if mti_cat_variants else False,
    aca_part_rate: lambda dic: 00.0000,
    aca_part_no_min_order: lambda dic: True if (dic[mti_cat_productgroup_id] in
                                                mti_no_min_order_category_list) else False,
    #aca_part_stock_id: lambda dic: 0,
    aca_part_availability: lambda dic: dic[mti_cat_store] + (('; R:' + dic[mti_cat_reserved])
                                                             if dic[mti_cat_reserved] != '0' else ''),
    aca_part_warehouse: lambda dic: '',
    aca_part_dsc_url: lambda dic: 'https://url',
    aca_part_pic_url: lambda dic: 'https://url',
    aca_part_group_id: lambda dic: [dic[mti_cat_productgroup_id]] if dic[mti_cat_productgroup_id] else [],
    aca_part_group_name: lambda dic: 'N/A',  # Будет заполнен при применении extended info
    aca_src_index: lambda dic: '',
}



mti_config = {
    "name": "MTI",
    "error": {
        "status_path": "$.response.status",
        "ok_value": "1",
        "message_path": "$.response.error",
    },
    "cat": {
        "kind": "items",
        "path": "$.response.result.productgroup[*].products.product",
    },
    "grp": {
        "kind": "groups",
        "path": "$.root.categorieslist.category[*]",
        "transform": {
            "kind": "fields",
            "fields": ["@parentID", "@id", "#text"],
        },
    },
    "source_descriptor": mti_descriptor,
    "to_own": mti_to_own,
}
