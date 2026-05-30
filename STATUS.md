# Status

Date: 2026-05-29

## Goal

Rewrite the old supplier-catalog parsing/conversion layer with a data-first,
maintainable structure:

- shared parsing/conversion engine in code;
- supplier-specific paths, schemas, field descriptors, and mappings in config modules;
- one supplier = one config module;
- parsed supplier catalogs can be converted to our own catalog format.

## Current Structure

Main engine:

- `supplier.py`
  - `parse_response(data, rq_typ, supplier_config)`
  - `convert_products_to_own(products, source_descriptor, mapping)`
  - `parse_catalog_to_own(data, supplier_config)`

Supplier configs:

- `supplier_config/common.py`
  - own-catalog field keys and field descriptors:
    - `OwnKey`
    - `FieldSpec`
    - `OWN_FIELDS`
    - `own_descriptor`
- `supplier_config/erc.py`
  - ERC response parsing config
  - ERC source field descriptor
  - ERC -> own mapping
- `supplier_config/mti.py`
  - MTI response parsing config only
- `supplier_config/muk.py`
  - MUK response parsing config only
- `supplier_config/asb.py`
  - ASB response parsing config only
- `supplier_config/__init__.py`
  - registry: `supplier_configs`

Smoke/manual checks:

- `supplier_test.py` checks parsing fixtures in `samples/`.

Documentation:

- `README.md` describes the full path and how to add a new supplier.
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

- ERC -> own is implemented in `supplier_config/erc.py`.
- MTI -> own is not implemented yet.
- MUK -> own is not implemented yet.
- ASB -> own is not implemented yet.

## Verification

Last successful checks:

```powershell
python supplier_test.py
python -m py_compile supplier.py helpers.py supplier_config\__init__.py supplier_config\common.py supplier_config\erc.py supplier_config\mti.py supplier_config\muk.py supplier_config\asb.py supplier_test.py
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
All supplier parser checks passed.
```

Also checked:

```powershell
python -m py_compile supplier.py
```

Full-path ERC conversion is now available through:

```python
from supplier import parse_catalog_to_own
from supplier_config import erc_config

own_products = parse_catalog_to_own(data, erc_config)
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
- `supplier_config/*.py`

Remaining dev/check files:

- `supplier_test.py`
- `samples/`

## Public API

Export/use these functions from `supplier.py`:

- `parse_response(data, rq_typ, supplier_config)`
- `convert_products_to_own(products, source_descriptor, mapping)`
- `parse_catalog_to_own(data, supplier_config)`

## User TODO

Create source field descriptors and own-catalog mapping tables for the three
remaining suppliers:

- MTI
- MUK
- ASB

For each supplier, add to its config module:

- supplier key enum, for example `MtiKey`;
- source field descriptor, for example `MTI_FIELDS`;
- descriptor instance, for example `mti_descriptor`;
- mapping table, for example `mti_to_own`;
- add `"source_descriptor"` and `"to_own"` to `<supplier>_config`.

## Likely Next Steps

- Implement MTI -> own mapping.
- Implement MUK -> own mapping.
- Implement ASB -> own mapping.
- Add full-path tests for each supplier once its mapping exists.
- Later: move hardcoded correction rows such as ERC `extra_rows` to external CSV.
