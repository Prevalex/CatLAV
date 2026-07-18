# Supplier Catalog Parsing

This package separates supplier-specific knowledge from shared parsing logic.

Runtime dependencies used by the engine:

- `python-jsonpath`
- `requests`
- `xmltodict`

## Full Path In An Application

Application code can use the engine at three levels:

1. `fetch_response()` - download and decode the supplier response.
2. `fetch_and_parse_response()` - download and extract supplier products/groups.
3. `fetch_catalog_to_own()` - download, parse, and convert a product catalog to own format.

Example:

```python
from supplier import (
    fetch_and_parse_response,
    fetch_catalog_to_own,
    fetch_response,
)
from supplier_config import erc

secrets = {
    "erc_email": "...",
    "erc_pass": "...",
}

raw_data = fetch_response("cat", erc.supplier_config, variables=secrets)
supplier_products = fetch_and_parse_response(
    "cat",
    erc.supplier_config,
    variables=secrets,
)
own_products = fetch_catalog_to_own(erc.supplier_config, variables=secrets)
```

When the supplier is chosen dynamically, use the package registry:

```python
from supplier import fetch_catalog_to_own
from supplier_config import supplier_configs

supplier_config = supplier_configs["erc"]
own_products = fetch_catalog_to_own(
    supplier_config,
    variables=secrets,
)
```

`supplier.py` is the engine. It knows how to:

- prepare and execute configured HTTP requests;
- decode JSON and XML responses;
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
  transport.py  # request URLs, methods, formats, templates, credentials names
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
5. Add configured requests in `transport.py`:

```python
REQUESTS = {
    "cat": {
        "source": "http",
        "method": "GET",
        "url": "https://supplier.example/api/catalog",
        "response_format": "json",
        "params": {"token": "{supplier_token}"},
        "required_variables": ("supplier_token",),
        "timeout": 120,
    },
}
```

Use `prepare_variables` only when a request has values that must be calculated
at runtime, such as the MTI timestamp/signature.

6. Add the supplier response config in `__init__.py`:

```python
from .mapping import supplier_to_own
from .schema import TAG, supplier_descriptor
from .transport import REQUESTS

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
    "requests": REQUESTS,
}
```

7. Register it in `supplier_config/__init__.py` if the supplier should be available by string name through `supplier_configs`.
8. Add samples and extend `supplier_test.py`.

## Credentials

Supplier configs contain only credential variable names and templates. The
application is responsible for reading `.env`, environment variables, or
another secret store and passing a mapping through `variables=`.

Current required variables:

| Supplier | Request | Variables |
| --- | --- | --- |
| ERC | `cat`, `grp`, `cur` | `erc_email`, `erc_pass` |
| MTI | `cat` | `mti_id`, `mti_key`; optional `mti_warehouse` |
| MTI | `grp` | `mti_catalog_key` |
| MUK | `cat`, `grp`, `cur` | `muk_sid` |
| ASB | `cat`, `ext` | `asbis_user`, `asbis_pass` |

Example with `python-dotenv` in application code:

```python
from dotenv import dotenv_values
from supplier import fetch_catalog_to_own
from supplier_config import erc

secrets = dotenv_values(".env")
own_products = fetch_catalog_to_own(
    erc.supplier_config,
    variables=secrets,
)
```

## Generating A Supplier Package

`tools/codegen.py` can generate the first version of a supplier package from a
JSON file that is already a product list, or from an object with a `prod_list`
key:

```powershell
python tools\codegen.py --tag mti --input path\to\products.json --out supplier_config
```

The generated package is created as `supplier_config/<tag>/`. Tags are
normalized to lowercase, so `--tag MTI`, `--tag Mti`, and `--tag mti` all create
`supplier_config/mti/`. It includes `__init__.py`, `schema.py`, `mapping.py`,
and a request stub in `transport.py`. Existing package files are not overwritten
unless `--force` is passed.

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
- Keep saving, backups, and output folder policy in application code; fetch functions return Python data.
