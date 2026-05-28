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
from supplier_config import erc_config

data = load_json_somehow(...)

supplier_products = parse_response(data, "cat", erc_config)
own_products = parse_catalog_to_own(data, erc_config)
groups = parse_response(data, "grp", erc_config)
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

One supplier should normally have one config module:

```text
supplier_config/erc.py
supplier_config/mti.py
supplier_config/muk.py
supplier_config/asb.py
```

The package registry is in:

```text
supplier_config/__init__.py
```

## Adding A Supplier

1. Create `supplier_config/<supplier>.py`.
2. Add the supplier response config:

```python
supplier_config = {
    "name": "SUPPLIER",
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
}
```

3. If catalog conversion to own format is needed, add:

```python
class SupplierKey(StrEnum):
    code = "code"
    name = "name"

SUPPLIER_FIELDS = {
    SupplierKey.code: FieldSpec(SupplierKey.code, str, to_str, xl_cell_type_text, "", False),
    SupplierKey.name: FieldSpec(SupplierKey.name, str, to_str, xl_cell_type_text, "", False),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)

supplier_to_own = {
    OwnKey.PartNum: lambda dic: dic[SupplierKey.code],
    OwnKey.PartName: lambda dic: dic[SupplierKey.name],
}

supplier_config["source_descriptor"] = supplier_descriptor
supplier_config["to_own"] = supplier_to_own
```

4. Register it in `supplier_config/__init__.py`.
5. Add samples and extend `supplier_test.py`.

## Notes

- Use `StrEnum` keys (`OwnKey.PartNum`, `ErcKey.code`) instead of raw strings or `.key` access.
- Keep simple field mappings in `*_to_own` dictionaries.
- Move non-trivial business rules into named functions, then reference those functions from the mapping.
- Keep request/network errors outside this layer unless the supplier encodes them inside the response body.
