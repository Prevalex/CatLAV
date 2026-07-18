# Status

Date: 2026-07-18

## Goal

Rewrite the old supplier-catalog parsing/conversion layer with a data-first,
maintainable structure:

- shared parsing/conversion engine in code;
- supplier-specific paths, schemas, field descriptors, and mappings in config packages;
- one supplier = one public config package;
- parsed supplier catalogs can be converted to our own catalog format.

## Current Structure

Main engine:

- `supplier.py`
  - `fetch_response(rq_typ, supplier_config, ...)`
  - `fetch_and_parse_response(rq_typ, supplier_config, ...)`
  - `fetch_catalog_to_own(supplier_config, ...)`
  - `parse_response(data, rq_typ, supplier_config)`
  - `convert_products_to_own(products, source_descriptor, mapping)`
  - `parse_catalog_to_own(data, supplier_config)`
- `local_utils.py`
  - small local helpers formerly imported from private `alib`:
    - `short_uid`
    - `curr_date_stamp`
    - `safe_url`
    - `is_re_match_of_str`
    - `match_dict_by_key_value`
    - `map_dic_to_dic`
    - `apply_cvt_dict_to_dicts`

Supplier configs:

- `supplier_config/common.py`
  - own-catalog field keys and field descriptors:
    - `OwnKey`
    - `FieldSpec`
    - `OWN_FIELDS`
    - `own_descriptor`
- `supplier_config/converters.py`
  - local conversion helpers used by field descriptors:
    - `to_str`
    - `to_int`
    - `to_float`
    - `to_bool`
    - `to_any`
    - `*_none`
- `supplier_config/erc/`
  - ERC transport/request config
  - ERC response parsing config
  - ERC source field descriptor
  - ERC -> own mapping
- `supplier_config/mti/`
  - MTI transport/request config, including dynamic signature preparation
  - MTI response parsing config
  - MTI source field descriptor
  - MTI -> own mapping
- `supplier_config/muk/`
  - MUK transport/request config
  - MUK response parsing config
  - MUK source field descriptor
  - MUK -> own mapping
- `supplier_config/asb/`
  - ASB transport/request config
  - ASB response parsing config
  - ASB source field descriptor
  - ASB -> own mapping
- `supplier_config/__init__.py`
  - registry: `supplier_configs`

Smoke/manual checks:

- `supplier_test.py` checks parsing fixtures in `samples/`.
- `tools/codegen.py` generates an initial supplier package from a product-list JSON file.

Documentation:

- `README.md` describes the full path and how to add a new supplier.
- `README.md` uses package-style imports such as `from supplier_config import erc`
  and recommends starting new supplier configs with `tools/codegen.py`.
- `supplier.py` has current module/function docstrings for the public API.

## Current Capabilities

Parsing server responses:

- ERC:
  - `cat` supported.
  - `grp` supported.
  - error response supported.
  - temporary `extra_rows` correction for the missing ERC group:
    `["102", "13", "01", "03", "Офісні програми для дому / малого офісу"]`.
- MTI:
  - `cat` supported.
  - `grp` supported.
  - error response supported.
- MUK:
  - `cat` supported.
  - `grp` supported.
  - error response supported.
- ASB:
  - `cat` supported.
  - `grp` not supported.
  - request errors are expected to be handled at the requests layer, not in JSON.

Conversion to own catalog:

- ERC -> own is implemented in `supplier_config/erc/`.
- MTI -> own is implemented in `supplier_config/mti/`.
- MUK -> own is implemented in `supplier_config/muk/`.
- ASB -> own is implemented in `supplier_config/asb/`.

Configured supplier loading:

- ERC: `cat`, `grp`, `cur`.
- MTI: `cat`, `grp`.
- MUK: `cat`, `grp`, `cur`.
- ASB: `cat`, `ext`.
- Credentials are supplied at runtime through `variables`; configs store no secrets.
- JSON and XML responses are decoded by `supplier.fetch_response`.

Internal dependencies:

- Runtime code no longer imports private `alib`.
- New generated schemas import converters from `supplier_config.converters`.
- New generated supplier packages use lowercase tags and create `__init__.py`, `schema.py`, and `mapping.py`.
- Supplier packages use the same internal public names:
  `SupplierKey`, `SUPPLIER_FIELDS`, `supplier_descriptor`, `supplier_to_own`, and `supplier_config`.

## Verification

Last successful checks:

```powershell
python supplier_test.py
python -m py_compile supplier.py helpers.py local_utils.py supplier_config\__init__.py supplier_config\common.py supplier_config\converters.py supplier_config\erc\__init__.py supplier_config\erc\schema.py supplier_config\erc\helpers.py supplier_config\erc\mapping.py supplier_config\erc\transport.py supplier_config\mti\__init__.py supplier_config\mti\schema.py supplier_config\mti\helpers.py supplier_config\mti\mapping.py supplier_config\mti\transport.py supplier_config\muk\__init__.py supplier_config\muk\schema.py supplier_config\muk\helpers.py supplier_config\muk\mapping.py supplier_config\muk\transport.py supplier_config\asb\__init__.py supplier_config\asb\schema.py supplier_config\asb\helpers.py supplier_config\asb\mapping.py supplier_config\asb\transport.py supplier_test.py tools\codegen.py
rg "from alib|import alib" .
```

Expected `supplier_test.py` result:

```text
erc.cat: OK (10)
erc.grp: OK (1254)
mti.cat: OK (10)
mti.grp: OK (382)
muk.cat: OK (10)
muk.grp: OK (138)
asb.cat: OK (10)
erc.err: OK (erc: Ответ: "Користувача не знайдено, IP:176.241.129.19"
  Код ответа: 104)
mti.err: OK (mti: Ответ: "Неверная цифровая подпись"
  Код ответа: 3)
muk.err: OK (muk: Ответ: "В доступе отказано. Пользователь не найден или заблокирован.")
erc.own: OK (10)
mti.own: OK (10)
muk.own: OK (10)
asb.own: OK (10)
erc.fetch: OK
mti.fetch: OK
asb.fetch: OK
muk.fetch: OK
missing.credentials: OK
All supplier parser checks passed.
```

Also checked:

```powershell
python tools\codegen.py --tag ERC --input samples\erc.cat.in.json --out tools\_tmp_codegen --bool-fields monitor,serialControl,stock,isNewWare,isAllreadyExistWare,isNotmakingWare,isTransitU,isTransitW,isTransitY,isMarked
python -m py_compile tools\_tmp_codegen\erc\__init__.py tools\_tmp_codegen\erc\schema.py tools\_tmp_codegen\erc\mapping.py
```

Full-path ERC conversion is now available through:

```python
from supplier import parse_catalog_to_own
from supplier_config import erc

own_products = parse_catalog_to_own(data, erc.supplier_config)
```

The output uses own-catalog keys such as `DistName`, `PartNum`, `PartURL`.

## Cleanup

Removed obsolete scaffolding:

- `catalog.py`
- `catalog_erc.py`
- `QUESTION.md`
- `run_path_test.py`
- `deprecated/`

Remaining package/runtime Python files:

- `supplier.py`
- `helpers.py`
- `local_utils.py`
- `supplier_config/*.py`
- `supplier_config/erc/*.py`
- `supplier_config/mti/*.py`
- `supplier_config/muk/*.py`
- `supplier_config/asb/*.py`

Remaining dev/check files:

- `supplier_test.py`
- `samples/`
- `tools/codegen.py`
- `tools/*_stub.py`

## Public API

Export/use these functions from `supplier.py`:

- `parse_response(data, rq_typ, supplier_config)`
- `convert_products_to_own(products, source_descriptor, mapping)`
- `parse_catalog_to_own(data, supplier_config)`
- `fetch_response(rq_typ, supplier_config, ...)`
- `fetch_and_parse_response(rq_typ, supplier_config, ...)`
- `fetch_catalog_to_own(supplier_config, ...)`

## Likely Next Steps

- Add expected-output fixtures for own-catalog conversion if the mapping behavior stabilizes.
- Optionally add opt-in integration tests that call supplier servers with real credentials.
- Consider adding focused unit tests for `supplier_config/converters.py`, `local_utils.py`, and `tools/codegen.py`.
- Later: move hardcoded correction rows such as ERC `extra_rows` to external CSV.
