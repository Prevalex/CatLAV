# Supplier Catalog Parsing

This package separates supplier-specific knowledge from shared parsing logic.

## Full Path In An Application

Application code should keep IO outside the parser:

1. Load server response into Python data (`dict` / `list`).
2. Choose supplier config.
3. Parse supplier response.
4. For product catalogs, optionally convert supplier products to the own catalog format.
5. Save/export the result.

Example:

```python
from supplier import parse_catalog_to_own, parse_response
from supplier_config import erc

data = load_json_somehow(...)

supplier_products = parse_response(data, "cat", erc.supplier_config)
own_products = parse_catalog_to_own(data, erc.supplier_config)
groups = parse_response(data, "grp", erc.supplier_config)
```

When the supplier is chosen dynamically, use the package registry:

```python
from supplier_config import supplier_configs

supplier_config = supplier_configs["erc"]
own_products = parse_catalog_to_own(data, supplier_config)
```

`supplier.py` is the engine. It knows how to:

- check supplier error responses;
- extract `cat` and `grp` data using JSONPath;
- run configured transforms;
- convert parsed supplier products to the own product format when the supplier config provides that mapping.

`supplier_config/` contains data and supplier-specific rules.

## Config Layout

Shared own-catalog definitions live in:

```text
supplier_config/common.py
```

One supplier should normally have one public config package:

```text
supplier_config/erc/
supplier_config/mti/
supplier_config/muk/
supplier_config/asb/
```

Supplier packages use this layout:

```text
supplier_config/<supplier>/
  __init__.py   # public config assembly and exports
  schema.py     # supplier key enum, field specs, descriptor
  mapping.py    # supplier -> own-catalog mapping
  helpers.py    # optional supplier-specific helper functions and constants
```

The package registry is in:

```text
supplier_config/__init__.py
```

It is used when application code or tests choose a supplier by string name.

## Adding A Supplier

1. Generate the initial package with `tools/codegen.py`, or create `supplier_config/<supplier>/` manually.
2. Add or review `schema.py` with the supplier tag, key enum, and source descriptor:

```python
TAG = "supplier"


class SupplierKey(StrEnum):
    code = "code"
    name = "name"

SUPPLIER_FIELDS = {
    SupplierKey.code: FieldSpec(SupplierKey.code, str, to_str, xl_cell_type_text, "", False),
    SupplierKey.name: FieldSpec(SupplierKey.name, str, to_str, xl_cell_type_text, "", False),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)
```

3. Add `mapping.py` with the own-catalog mapping:

```python
supplier_to_own = {
    OwnKey.PartNum: lambda dic: dic[SupplierKey.code],
    OwnKey.PartName: lambda dic: dic[SupplierKey.name],
}
```

4. Add `helpers.py` if the mapping needs supplier-specific helper functions.
5. Add the supplier response config in `__init__.py`:

```python
from .mapping import supplier_to_own
from .schema import TAG, supplier_descriptor

supplier_config = {
    "name": TAG,
    "error": {...},
    "cat": {
        "kind": "items",
        "path": "$.path.to.products[*]",
    },
    "grp": {
        "kind": "groups",
        "path": "$.path.to.groups[*]",
        "transform": {...},
    },
    "source_descriptor": supplier_descriptor,
    "to_own": supplier_to_own,
}
```

6. Register it in `supplier_config/__init__.py` if the supplier should be available by string name through `supplier_configs`.
7. Add samples and extend `supplier_test.py`.

## Generating A Supplier Package

`tools/codegen.py` can generate the first version of a supplier package from a
JSON file that is already a product list, or from an object with a `prod_list`
key:

```powershell
python tools\codegen.py --tag mti --input path\to\products.json --out supplier_config
```

The generated package is created as `supplier_config/<tag>/`. Tags are
normalized to lowercase, so `--tag MTI`, `--tag Mti`, and `--tag mti` all create
`supplier_config/mti/`. Existing package files are not overwritten unless
`--force` is passed.

String values such as `0` / `1` are inferred as integers by default. If a field
should be treated as boolean, pass its source key explicitly:

```powershell
python tools\codegen.py --tag erc --input path\to\products.json --out supplier_config --bool-fields monitor,stock
```

## Notes

- Use `StrEnum` keys (`OwnKey.PartNum`, `SupplierKey.code`) instead of raw strings or `.key` access.
- Keep runtime code independent from private helper libraries such as `alib`; shared conversions live in `supplier_config/converters.py`.
- Keep simple field mappings in `supplier_to_own` dictionaries.
- Move non-trivial business rules into named functions, then reference those functions from the mapping.
- Internal supplier modules should not import their package `__init__.py`; import from sibling modules such as `.schema` and `.helpers`.
- Use `helpers.py` rather than `aux.py`, because `AUX` is a reserved filename on Windows.
- Keep request/network errors outside this layer unless the supplier encodes them inside the response body.
