# Building an Application and Supplier Configurations with CatLAV

This guide is for a person whose task is to:

1. install CatLAV;
2. define an application-owned catalog model;
3. describe one or more supplier data sources;
4. register those supplier configurations;
5. fetch, parse, and map supplier data through the public API.

The examples are intentionally generic. Concrete supplier configurations and
the application-owned catalog model live in an application repository such as
[CatApp](https://github.com/Prevalex/CatApp), not in CatLAV.

## 1. The mental model

CatLAV implements a data-driven pipeline:

```text
request ID
→ HTTP request or file read
→ response decoding
→ supplier-level error validation
→ parser selected by response kind
→ supplier records
→ source-field conversion
→ application mapping
→ own catalog records
```

The application owns all business vocabulary and supplier knowledge:

- supplier names;
- request IDs;
- response kinds;
- credentials and endpoint URLs;
- supplier field schemas;
- the own catalog schema;
- mappings from supplier records to own records.

The `catlav` library owns only the reusable execution machinery. It never
imports your application and does not know the names of your suppliers or
response kinds.

### Request ID and response kind are different

These are two independent application-defined names:

| Name | Selects | Defined in |
| --- | --- | --- |
| `request_id` | One concrete transport rule: where and how to get data | Application `RequestId` and a key in `supplier_config["requests"]` |
| `response_kind` | The semantic meaning of the decoded data and its parser/mapping | The application vocabulary and each request rule |

For example:

```text
request_id="daily_price"       → response_kind="catalog"
request_id="warehouse_stock"   → response_kind="catalog"
request_id="category_tree"     → response_kind="groups"
```

Names may happen to match, but CatLAV never derives one from the other.

## 2. Installation

CatLAV requires Python 3.11 or newer.

From a package index:

```powershell
python -m pip install catlav
```

From a local CatLAV checkout:

```powershell
python -m pip install -e .
```

Install XLSX support when a supplier uses Excel files:

```powershell
python -m pip install -e ".[xlsx]"
```

For CatLAV development and tests:

```powershell
python -m pip install -e ".[dev]"
```

The distribution installs the runtime `catlav` package and the separate
`catlav_scaffold` authoring package, exposed as `catlav-scaffold`. Your
application, its `.env` loader, configurations, and dependencies remain
application-owned and are not packaged with CatLAV.

## 3. Recommended application layout

The names are examples; only valid Python package structure matters.

```text
catalog_app/
├── __init__.py
├── runtime.py
└── catalog_config/
    ├── __init__.py
    ├── settings.py
    ├── request_ids.py
    ├── response_kinds.py
    ├── schema.py
    └── suppliers/
        ├── __init__.py
        └── example_supplier/
            ├── __init__.py
            ├── transport.py
            ├── schema.py
            ├── mapping.py
            └── helpers.py          # optional
```

| File | Purpose |
| --- | --- |
| `catalog_config/request_ids.py` | Declares the transport request vocabulary used by the application |
| `catalog_config/response_kinds.py` | Declares the semantic response vocabulary supported by the application |
| `catalog_config/schema.py` | Declares output keys and optional metadata for the application's own catalog |
| `catalog_config/settings.py` | Selects supplier configuration packages without creating runtime objects |
| `runtime.py` | Creates the application `CatLAV` facade from declarative settings |
| `transport.py` | Declares request IDs, sources, endpoint/path templates, formats, and required runtime variables |
| `schema.py` | Declares supplier record keys and source-field converters |
| `mapping.py` | Maps one converted supplier record to one own catalog record |
| supplier `__init__.py` | Assembles and exports the top-level `supplier_config` mapping |
| `helpers.py` | Contains supplier-specific calculations that do not belong in the generic engine |

The `catalog_config` name is a recommended default, not a library requirement.
The `suppliers/` package may contain any number of immediate child packages.
Each child that participates in discovery must export `supplier_config`.

### Optional scaffolding with `catlav-scaffold`

The installed CatLAV distribution includes an authoring CLI that can infer an
initial own model from a JSON catalog containing a root product list or a
top-level `prod_list` key:

```powershell
catlav-scaffold own `
    --input path\to\own-catalog.json `
    --out catalog_app\catalog_config\schema.py
```

Every generated type carries this comment:

```python
str,  # TODO: inferred type; verify against the data contract.
```

The comment is intentional. A finite data sample cannot establish the full
application contract. Numeric-looking strings remain strings by default so
that identifiers and leading zeroes are not destroyed. Use repeatable
`--field-type FIELD=TYPE` options for deliberate overrides.

If a reviewed own schema already exists, do not run the `own` command against
it. Supplier scaffolding imports `OwnKey` from the dotted `--own-module` and
uses its members as the canonical mapping targets. It never modifies that
module. The module must therefore be importable from the current Python
environment and importing it must not construct runtime objects or perform I/O.

Before running the `supplier` command, declare `RequestId` and `ResponseKind`
as described in section 4. Supplier scaffolding writes imports of those
application-owned enums into the generated package; it does not create or edit
their modules.

Generate one supplier package from a source catalog and the reviewed own
module:

```powershell
catlav-scaffold supplier `
    --name example_supplier `
    --input path\to\source-catalog.json `
    --own-module catalog_app.catalog_config.schema `
    --out catalog_app\catalog_config\suppliers
```

`python -m catlav_scaffold` is an equivalent entry point. `--own-module` is a
dotted Python import name, not a filesystem path, because the generated
`mapping.py` must import that same application-owned `OwnKey`. With a regular
root package layout, run the command from the application project root. With a
`src/` layout, install the application into the active environment first,
usually with `python -m pip install -e .`.

This creates `__init__.py`, `schema.py`, `mapping.py`, and `transport.py`.
The initial transport is an executable file request whose path is supplied at
runtime. It provides a local loading/parsing test before production HTTP
details are added. Each `OwnKey` member receives an explicit mapping TODO that
raises `NotImplementedError` until implemented.

By default the tool infers
`catalog_app.catalog_config.request_ids` and
`catalog_app.catalog_config.response_kinds` next to the supplied own module.
The generated request uses `RequestId.catalog` and `ResponseKind.catalog`.
Both members must already exist. For a nonstandard layout, pass explicit
modules:

```powershell
--request-ids-module my_app.contracts.request_ids `
--response-kinds-module my_app.contracts.response_kinds
```

`--request-id` and `--response-kind` select independent enum member names.
Their values must be canonical lowercase Python identifiers.

Without a join, no transformed own catalog is needed. The generated
`mapping.py` shows `OwnKey` and `SupplierKey` together so the rules can be
implemented directly after generation.

#### Optional paired mapping inference

`--own-input`, `--own-product-list-key`, and `--join` are used only for
optional direct mapping inference. If a transformed own catalog for the same
supplier snapshot already exists, provide unique source and own join fields:

```powershell
--join SupplierCode=OwnCode `
--own-input path\to\own-catalog.json
```

`--join` requires `--own-input`, and `--own-input` without `--join` is rejected.
If the paired own product list is not stored under `prod_list`, add for example
`--own-product-list-key products`. That option has no role in normal generation.

Only a single exact source-field match across every joined pair is emitted as
an inferred mapping. It is still marked:

```python
# TODO: inferred mapping; verify against the business rules.
```

All other fields are marked `TODO: mapping requires implementation.` and
raise `NotImplementedError` until completed. The generator deliberately does
not attempt to replace supplier-specific business analysis.

If no stable unique join exists, omit all three paired options and implement
the mappings manually. Top-level values next to the product list are retained
as catalog header metadata during loading, but they are not used to generate
product mappings: the current mapping contract receives one product record,
not the catalog header.

## 4. Declare the application's request and response vocabularies

Create `catalog_app/catalog_config/response_kinds.py`:

```python
from enum import StrEnum


class ResponseKind(StrEnum):
    catalog = "catalog"
    groups = "groups"
    availability = "availability"


RESPONSE_KINDS: tuple[ResponseKind, ...] = tuple(ResponseKind)
```

Rules:

- the vocabulary belongs to the application, not to CatLAV;
- values must be non-empty canonical lowercase strings;
- each request rule declares exactly one response kind;
- each parser and mapping key must belong to the same vocabulary;
- a supplier may implement only the subset it supports;
- a response kind does not automatically imply a parser or mapping.

`catalog`, `groups`, and `availability` are examples, not library keywords.

Supplier scaffolding also requires an explicit request vocabulary. Create
`catalog_app/catalog_config/request_ids.py`:

```python
from enum import StrEnum


class RequestId(StrEnum):
    catalog = "catalog"
    daily_price = "daily_price"
    category_tree = "category_tree"


REQUEST_IDS: tuple[RequestId, ...] = tuple(RequestId)
```

CatLAV does not require or store this vocabulary. It is an application-owned
discipline: supplier configs use enum members and application contract tests
verify that every configured request key belongs to `REQUEST_IDS`. The
scaffold default `--request-id catalog` therefore resolves to the declared
`RequestId.catalog` member.

## 5. Define the own catalog

The own catalog is the stable application-facing representation shared by all
suppliers. At minimum, define its output keys in
`catalog_app/catalog_config/schema.py`:

```python
from enum import StrEnum


class OwnKey(StrEnum):
    part_number = "part_number"
    name = "name"
    vendor = "vendor"
    price = "price"
    stock = "stock"
```

CatLAV converts `StrEnum` mapping keys to ordinary strings in output records.
A mapped result therefore looks like:

```python
{
    "part_number": "A-100",
    "name": "Example keyboard",
    "vendor": "Example Corp",
    "price": 49.5,
    "stock": 3,
}
```

The mapping dictionary is the active output contract. CatLAV currently does
not require or validate a target `ProductDescriptor`. An application may
define one for export metadata, database schemas, spreadsheets, or its own
validation, but the CatLAV mapping pipeline consumes only the supplier source
descriptor.

For example, optional application-owned metadata can use the same descriptor
types:

```python
from catlav import FieldSpec, ProductDescriptor


OWN_FIELDS = {
    OwnKey.part_number: FieldSpec(
        OwnKey.part_number,
        str,
        None,
        "text",
        "Canonical product code",
    ),
    OwnKey.price: FieldSpec(
        OwnKey.price,
        float,
        None,
        "currency",
        "Application price",
    ),
}

own_descriptor = ProductDescriptor(OWN_FIELDS)
```

This object does not automatically validate mapped results. If the
application needs target validation, it must apply that policy itself.

## 6. Describe supplier fields

Create `catalog_app/catalog_config/suppliers/example_supplier/schema.py`:

```python
from enum import StrEnum

from catlav import FieldSpec, ProductDescriptor
from catlav.converters import to_float, to_int, to_str


SUPPLIER_NAME = "example_supplier"


class SupplierKey(StrEnum):
    sku = "sku"
    title = "title"
    brand = "brand"
    net_price = "net_price"
    quantity = "quantity"


SUPPLIER_FIELDS = {
    SupplierKey.sku: FieldSpec(
        SupplierKey.sku,
        str,
        to_str,
        "text",
        "Supplier product code",
    ),
    SupplierKey.title: FieldSpec(
        SupplierKey.title,
        str,
        to_str,
        "text",
        "Product name",
    ),
    SupplierKey.brand: FieldSpec(
        SupplierKey.brand,
        str,
        to_str,
        "text",
        "Vendor name",
    ),
    SupplierKey.net_price: FieldSpec(
        SupplierKey.net_price,
        float,
        to_float,
        "number",
        "Net price",
    ),
    SupplierKey.quantity: FieldSpec(
        SupplierKey.quantity,
        int,
        to_int,
        "number",
        "Available quantity",
    ),
}


supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)
```

### `FieldSpec` reference

```python
FieldSpec(
    key,
    typ,
    fun,
    fmt,
    txt="",
    opt=False,
)
```

| Argument | Meaning |
| --- | --- |
| `key` | Source-record key. It must equal the key used in the descriptor mapping |
| `typ` | Expected Python type metadata: a type, a tuple of types, or `typing.Any` |
| `fun` | Converter called for this field before mapping, or `None` |
| `fmt` | Application-defined presentation/storage format label |
| `txt` | Optional human-readable description |
| `opt` | Application metadata indicating whether the field is optional |

The current CatLAV mapping pipeline actively consumes `key` and `fun`.
`typ`, `fmt`, `txt`, and `opt` are validated as descriptor metadata and remain
available to the application.

Converters are applied to fields that are present in each parsed record.
Unknown fields remain unchanged. Missing fields are not synthesized; a mapping
callable that accesses a missing key will normally raise `KeyError`.

Built-in tolerant converters are available from `catlav.converters`:

- `to_any`;
- `to_bool`, `to_bool_none`;
- `to_str`, `to_str_none`;
- `to_int`, `to_int_none`;
- `to_float`, `to_float_none`.

Use a custom converter when the supplier has a special representation:

```python
def to_decimal_comma(value: object) -> float:
    return float(str(value).replace(",", "."))
```

## 7. Map supplier records to the own catalog

Create `catalog_app/catalog_config/suppliers/example_supplier/mapping.py`:

```python
from catalog_app.catalog_config.schema import OwnKey

from .schema import SupplierKey


supplier_to_own = {
    OwnKey.part_number: lambda record, context: record[SupplierKey.sku],
    OwnKey.name: lambda record, context: record[SupplierKey.title],
    OwnKey.vendor: lambda record, context: record[SupplierKey.brand],
    OwnKey.price: lambda record, context: record[SupplierKey.net_price],
    OwnKey.stock: lambda record, context: record[SupplierKey.quantity],
}
```

Each value is called as `mapping(record, context)`. The record is a shallow
copy after source-field conversion; context contains prepared reference data.
Each function computes one output value. Functions that need no references
still accept the second argument.

Use named functions for business rules that deserve explanation or testing:

```python
from typing import Any, Mapping

from catlav import MappingContext


def available_stock(record: Mapping[str, Any], context: MappingContext) -> int:
    physical = int(record[SupplierKey.quantity])
    reserved = int(record.get("reserved", 0))
    return max(physical - reserved, 0)
```

Important mapping behavior:

- parsed supplier dictionaries are copied before conversion;
- source converters mutate only those shallow copies;
- original decoded and parsed dictionaries are not modified;
- target keys become plain strings in the returned records;
- converter and mapping exceptions propagate to the caller.

### Mapping context

**Breaking change in CatLAV 0.2:** all target field mapping functions receive
two arguments. Replace `lambda record: ...` with `lambda record, context: ...`.
There is no fallback to the old arity. Source-field converters in `FieldSpec`
and `prepare_variables` keep their existing signatures.

An existing one-record business helper can keep its own signature: bind it as
`lambda record, context: existing_helper(record)`. Only the callable stored in
the field mapping must accept both arguments.

The caller passes reference data with the keyword-only `context=` argument:

```python
resources = {"vendors": {"ACME": "Acme Incorporated"}}
products = parse_and_map_response(
    data, ResponseKind.catalog, supplier_config, context=resources,
)
```

A field rule can use it directly:

```python
OwnKey.vendor: lambda record, context: context["vendors"][record[SupplierKey.brand]]
```

`context=` is supported by `map_records`, `parse_and_map_response`,
`fetch_and_map_response`, `CatLAV.parse_and_map`, and `CatLAV.fetch_and_map`.
It accepts a mapping, including a public `MappingContext` instance, or `None`.
It is separate from transport `variables=` and is never sent to the HTTP client.

Every mapping operation creates a new `MappingContext`. All target field rules
and records in that operation share it. Its resource-name dictionary is copied
and read-only; later operations do not inherit it. Omission creates an empty
context. Missing resource names raise `KeyError`; wrong mapping arity raises
`TypeError`. Ordinary mapping exceptions propagate without retry or fallback.

Resource objects themselves are **shared**, not deeply copied or frozen. Treat
their contents as read-only, including dictionaries and taxonomy objects.
Application code owns names, formats and preparation of resources. CatLAV does
not load them automatically, cache them globally, or define category/vendor
vocabularies. Dependency-driven loading is outside this release's scope.

## 8. Declare transport requests

Create `catalog_app/catalog_config/suppliers/example_supplier/transport.py`:

```python
from __future__ import annotations

from typing import TYPE_CHECKING

from catalog_app.catalog_config.request_ids import RequestId
from catalog_app.catalog_config.response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestRule


REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.daily_price: {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "GET",
        "url": "{EXAMPLE_CATALOG_URL}",
        "response_format": "json",
        "params": {
            "token": "{EXAMPLE_TOKEN}",
        },
        "required_variables": (
            "EXAMPLE_CATALOG_URL",
            "EXAMPLE_TOKEN",
        ),
        "timeout": 120,
    },
    RequestId.category_tree: {
        "response_kind": ResponseKind.groups,
        "source": "http",
        "method": "GET",
        "url": "{EXAMPLE_GROUPS_URL}",
        "response_format": "json",
        "headers": {
            "Authorization": "Bearer {EXAMPLE_TOKEN}",
        },
        "required_variables": (
            "EXAMPLE_GROUPS_URL",
            "EXAMPLE_TOKEN",
        ),
        "timeout": 120,
    },
}
```

`RequestId.daily_price` and `RequestId.category_tree` are request IDs.
`ResponseKind.catalog` and `ResponseKind.groups` are their independently named
response kinds.

### Request rule fields

`RequestRule` is an exported `TypedDict` for IDE and static-checking support.
Runtime validation remains authoritative.

| Field | Used for | Semantics |
| --- | --- | --- |
| `response_kind` | all requests | Required semantic kind declared by the application |
| `source` | all requests | `"http"` or `"file"`; defaults to `"http"` |
| `method` | HTTP | HTTP method; defaults to `"GET"` |
| `url` | HTTP | Endpoint URL, usually containing runtime placeholders |
| `path` | file | `str` or `pathlib.Path`; may contain placeholders |
| `response_format` | all requests | Decoder name; defaults to `"json"` |
| `params` | HTTP | Query parameters passed to the HTTP client |
| `data` | HTTP | Form, text, XML, or bytes body passed as `data=` |
| `json` | HTTP | JSON-compatible body passed as `json=` |
| `headers` | HTTP | HTTP headers |
| `timeout` | HTTP | Per-rule timeout in seconds; engine default is 120 |
| `required_variables` | all requests | Names that must exist and be non-empty at runtime |
| `prepare_variables` | all requests | Callable that derives additional placeholder values |
| `base_path` | file | Base directory for a relative file path |
| `open_options` | text file | Arguments for `Path.open()`, such as `encoding` |
| `reader_options` | decoder | Options for JSON, XML, or CSV decoding |
| `load_options` | XLSX | Arguments for `openpyxl.load_workbook()` |
| `sheet_name` | XLSX | Sheet name or zero-based sheet index |
| `header_row` | `xlsx_dict` | One-based row containing column names |
| `skip_blank_rows` | XLSX | Whether to omit completely blank rows; default `True` |

Only `params`, `data`, `json`, and `headers` are forwarded as HTTP keyword
arguments. Use either `data` or `json` for one request body.

For `source="file"`, prefer `path`. `url` is accepted as a compatibility
alias, but should not be used in new file configurations.

### Runtime placeholders

CatLAV recursively formats strings in the complete request rule:

```python
{
    "url": "{EXAMPLE_CATALOG_URL}",
    "headers": {"Authorization": "Bearer {EXAMPLE_TOKEN}"},
    "params": {"warehouse": "{EXAMPLE_WAREHOUSE}"},
}
```

Pass matching values at runtime:

```python
variables = {
    "EXAMPLE_CATALOG_URL": "https://supplier.example/api/catalog",
    "EXAMPLE_TOKEN": "...",
    "EXAMPLE_WAREHOUSE": "MAIN",
}
```

Placeholder expansion is one pass. If a runtime value is itself a template,
resolve it in `prepare_variables` before the general request formatting stage.

CatLAV never reads `.env`. Loading environment variables, `.env`, or a secret
store is the application's responsibility.

### Calculated request values

Use `prepare_variables` for timestamps, signatures, warehouse selection, or
other supplier-specific derived values:

```python
from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Mapping

if TYPE_CHECKING:
    from catlav import RequestContext


def prepare_catalog_variables(
    context: RequestContext,
) -> Mapping[str, Any]:
    timestamp = (context.now or datetime.now(timezone.utc)).isoformat()
    token = str(context.variables["EXAMPLE_TOKEN"])
    return {
        "timestamp": timestamp,
        "signature": make_signature(timestamp, token),
        "warehouse": (
            context.warehouse
            or context.variables.get("EXAMPLE_WAREHOUSE")
            or "MAIN"
        ),
    }
```

Then reference the derived values from the request rule:

```python
{
    "data": {
        "timestamp": "{timestamp}",
        "signature": "{signature}",
        "warehouse": "{warehouse}",
    },
    "prepare_variables": prepare_catalog_variables,
}
```

Preparation order:

1. validate `required_variables`;
2. create immutable `RequestContext`;
3. call `prepare_variables`;
4. merge its returned mapping over runtime variables;
5. format placeholders in a deep copy of the request rule.

`RequestContext` contains:

| Attribute | Source |
| --- | --- |
| `variables` | The runtime `variables=` mapping |
| `warehouse` | Optional runtime `warehouse=` override |
| `now` | Optional runtime timestamp override, useful in tests |
| `base_path` | Optional runtime base directory |

The original rule and runtime mapping are not mutated.

## 9. HTTP and file response formats

HTTP and file sources use the same decoders:

| `response_format` | Decoded Python value |
| --- | --- |
| `json` | JSON-compatible dictionaries, lists, and scalar values |
| `xml` | Nested dictionaries/lists produced by `xmltodict` |
| `text` or `txt` | `str` |
| `bytes` or `bin` | `bytes` |
| `csv_list` | `list[list[str]]` from `csv.reader` |
| `csv_dict` | `list[dict[str, str]]` from `csv.DictReader` |
| `xlsx_list` or `xlsx` | `list[list[Any]]` |
| `xlsx_dict` | `list[dict[str, Any]]` using the configured header row |

`reader_options` are passed to the relevant JSON, XML, or CSV decoder.

XLSX loading defaults to:

```python
{
    "data_only": True,
    "read_only": True,
}
```

`data_only=True` reads values cached by the spreadsheet application; it does
not calculate formulas.

### File request example

```python
from pathlib import Path


REQUESTS = {
    "catalog_file": {
        "response_kind": ResponseKind.catalog,
        "source": "file",
        "path": Path("{CATALOG_DIR}") / "supplier.json",
        "response_format": "json",
        "required_variables": ("CATALOG_DIR",),
        "open_options": {"encoding": "utf-8"},
    },
}
```

Relative paths are resolved in this order:

1. the runtime `base_path=` argument;
2. `base_path` in the request rule;
3. the current working directory.

## 10. Configure parsers

A parser converts a decoded response into normalized intermediate records.
Parsers are stored under their semantic response kinds:

```python
PARSERS = {
    ResponseKind.catalog: {
        "kind": "items",
        "path": "$.products[*]",
    },
}
```

The response kind selects the parser rule. The parser rule's internal `kind`
selects the parser implementation. These are different concepts.

### `items` parser

```python
{
    "kind": "items",
    "path": "$.products[*]",
}
```

The JSONPath may match:

- one dictionary;
- a list of dictionaries;
- several dictionaries or lists.

The result is flattened into `list[dict]`. No matches, scalar matches, or
non-dictionary product elements raise `SupplierParseError`.

The same parser works for decoded JSON and decoded XML because it operates on
the Python value produced by the decoder.

### `groups` parser

A groups parser creates category rows:

```python
{
    "kind": "groups",
    "path": "$.categories[*]",
    "transform": {
        "kind": "fields",
        "fields": ["parent_id", "id", "name"],
    },
}
```

Supported transforms:

#### `fields`

```python
{
    "kind": "fields",
    "fields": ["parent_id", "id", "name"],
}
```

Returns one list containing the selected fields for every matched dictionary.

#### `split_field`

```python
{
    "kind": "split_field",
    "id_field": "path",
    "name_field": "name",
    "separator": ".",
    "strip_name": True,
}
```

Splits one hierarchical identifier and appends the category name.

#### `two_level_dict`

```python
{
    "kind": "two_level_dict",
    "name_field": "name",
    "children_field": "children",
}
```

The parser path must produce exactly one root dictionary. Each root key is a
parent ID. Parent and child dictionaries provide names through `name_field`.

Optional groups parser fields:

| Field | Meaning |
| --- | --- |
| `extra_rows` | Rows appended after transformation |
| `sort_by_code` | Sort rows by all columns except the final name column |

Only `items` and `groups` are current parser implementations. An application
may use either implementation under any declared semantic response kind.

## 11. Configure supplier-level error detection

Some suppliers return HTTP success while the decoded body reports an
application error. The optional top-level `error` mapping describes how to
recognize it.

`fetch()` does not automatically apply this rule. `fetch_and_parse()` and
`fetch_and_map()` apply it before parsing. For a transport-only response, call
`validate_response()` explicitly.

### Status contract

```python
ERROR = {
    "status_path": "$.status",
    "ok_value": "success",
    "message_path": "$.message",
}
```

If the status exists and differs from `ok_value`, CatLAV raises
`SupplierParseError`.

### Error flag contract

```python
ERROR = {
    "flag_path": "$.is_error",
    "error_value": True,
    "message_path": "$.message",
    "code_path": "$.code",
}
```

### Message-list contract

```python
ERROR = {
    "message_list_path": "$.errors[*].message",
}
```

A non-empty list containing only strings is treated as an error message list.

If no `error` section exists, supplier-level error validation is skipped.

## 12. Assemble `supplier_config`

Create `catalog_app/catalog_config/suppliers/example_supplier/__init__.py`:

```python
from __future__ import annotations

from typing import TYPE_CHECKING

from catalog_app.catalog_config.response_kinds import ResponseKind

from .mapping import supplier_to_own
from .schema import SUPPLIER_NAME, supplier_descriptor
from .transport import REQUESTS

if TYPE_CHECKING:
    from catlav import MappingRule


MAPPINGS: dict[ResponseKind, MappingRule] = {
    ResponseKind.catalog: {
        "source_descriptor": supplier_descriptor,
        "mapping": supplier_to_own,
    },
}


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {
        "status_path": "$.status",
        "ok_value": "success",
        "message_path": "$.message",
    },
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$.products[*]",
        },
        ResponseKind.groups: {
            "kind": "groups",
            "path": "$.categories[*]",
            "transform": {
                "kind": "fields",
                "fields": ["parent_id", "id", "name"],
            },
        },
    },
    "mappings": MAPPINGS,
    "requests": REQUESTS,
}


__all__ = ["supplier_config"]
```

### Top-level configuration reference

| Key | Required | Meaning |
| --- | --- | --- |
| `name` | for normal registration | Non-empty supplier name used by the registry and facade |
| `requests` | for fetching | Mapping of application request IDs to request rules |
| `error` | no | Supplier-level error detection applied before parsing |
| `parsers` | for parsed kinds | Mapping of response kinds to parser rules |
| `mappings` | for mapped kinds | Mapping of response kinds to mapping rules |

A mapping rule contains:

```python
{
    "source_descriptor": supplier_descriptor,
    "mapping": supplier_to_own,
}
```

The registry validates at application startup that:

- every request rule is a mapping;
- every request defines `response_kind`;
- request, parser, and mapping kinds are declared by the application;
- response kind names are canonical;
- supplier names are not duplicated.

Detailed transport and parser shape validation occurs when the relevant stage
is executed.

## 13. Register suppliers and create the facade

Create declarative settings in `catalog_app/catalog_config/settings.py`:

```python
from catlav import CatLAVSettings

from .response_kinds import RESPONSE_KINDS


catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_packages=("catalog_app.catalog_config.suppliers",),
)
```

Create runtime composition separately in `catalog_app/runtime.py`:

```python
from catlav import CatLAV

from .catalog_config.settings import catlav_settings


catlav = CatLAV(catlav_settings)
```

Importing `catalog_config` modules therefore does not build a registry. The
application imports `catlav` from `runtime` when it wants to execute the
pipeline.

`supplier_packages` contains dotted Python import names. Discovery:

1. imports the named parent package;
2. inspects only its immediate child packages;
3. imports each child package;
4. registers children that export `supplier_config`.

It does not recursively scan the filesystem and does not contact suppliers.

For explicit modules instead of package discovery:

```python
catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_modules=(
        "catalog_app.catalog_config.suppliers.example_supplier",
        "catalog_app.catalog_config.special_supplier_config",
    ),
)
```

For tests or already constructed configurations:

```python
from catlav import CatLAV, SupplierRegistry


registry = SupplierRegistry(
    response_kinds=RESPONSE_KINDS,
).register(supplier_config)

catlav = CatLAV(registry=registry)
```

Registry contents and credentials exist only in memory.

Supplier names are stripped and converted to lowercase during registration.
Facade lookup is exact, so use the resulting canonical lowercase name in API
calls.

## 14. Provide secrets and endpoint variables

Keep credentials and private endpoint values outside tracked Python files.
For example, an application-owned `.env` may contain:

```dotenv
EXAMPLE_CATALOG_URL=https://supplier.example/api/catalog
EXAMPLE_GROUPS_URL=https://supplier.example/api/categories
EXAMPLE_TOKEN=replace-with-a-real-secret
```

CatLAV does not load this file. Use your preferred application mechanism, for
example `os.environ`, `python-dotenv`, or a secret manager:

```python
import os


variables = {
    "EXAMPLE_CATALOG_URL": os.environ["EXAMPLE_CATALOG_URL"],
    "EXAMPLE_GROUPS_URL": os.environ["EXAMPLE_GROUPS_URL"],
    "EXAMPLE_TOKEN": os.environ["EXAMPLE_TOKEN"],
}
```

If using `python-dotenv`, add it to the application's dependencies rather than
to the CatLAV library.

Never commit `.env` or diagnostic dump directories. Masking diagnostic output
reduces risk but cannot prove that every supplier-specific secret was removed.

## 15. Fetch data through the facade

```python
from catalog_app.catalog_config.request_ids import RequestId
from catalog_app.runtime import catlav


decoded = catlav.fetch(
    "example_supplier",
    RequestId.daily_price,
    variables=variables,
)
```

`fetch()` performs transport and decoding. It returns the decoded Python value
and does not automatically apply supplier-level error detection.

Parse supplier records:

```python
supplier_records = catlav.fetch_and_parse(
    "example_supplier",
    RequestId.daily_price,
    variables=variables,
)
```

Fetch and map directly into the own catalog:

```python
own_products = catlav.fetch_and_map(
    "example_supplier",
    RequestId.daily_price,
    variables=variables,
)
```

The second argument is always a request ID.

### Process already decoded data

When data has already been loaded or replayed from a dump, use a response kind:

```python
from catalog_app.catalog_config.response_kinds import ResponseKind


supplier_records = catlav.parse(
    "example_supplier",
    decoded,
    ResponseKind.catalog,
)

own_products = catlav.parse_and_map(
    "example_supplier",
    decoded,
    ResponseKind.catalog,
)
```

Here the final argument is a response kind because no transport request is
being selected.

### Resolve a request by response kind

```python
request_id = catlav.resolve_request(
    "example_supplier",
    ResponseKind.catalog,
)
```

This works only when exactly one configured request has that kind. If several
requests share the kind, pass the desired request ID explicitly:

```python
request_id = catlav.resolve_request(
    "example_supplier",
    ResponseKind.catalog,
    request_id=RequestId.daily_price,
)
```

## 16. Public API levels

### Facade API

Use these methods in normal application code:

- `CatLAV.config(supplier)`;
- `CatLAV.fetch(supplier, request_id, ...)`;
- `CatLAV.fetch_and_parse(supplier, request_id, ...)`;
- `CatLAV.fetch_and_map(supplier, request_id, ...)`;
- `CatLAV.parse(supplier, data, response_kind)`;
- `CatLAV.parse_and_map(supplier, data, response_kind)`;
- `CatLAV.resolve_request(supplier, response_kind, ...)`.

### Low-level API

Use these when you already manage configuration selection:

- `fetch_response(request_id, supplier_config, ...)`;
- `fetch_and_parse_response(request_id, supplier_config, ...)`;
- `fetch_and_map_response(request_id, supplier_config, ...)`;
- `parse_response(data, response_kind, supplier_config)`;
- `parse_and_map_response(data, response_kind, supplier_config)`;
- `map_records(records, source_descriptor, mapping, *, context=None)`;
- `validate_response(data, supplier_config)`.

Runtime fetch options include:

- `variables=`;
- `warehouse=`;
- `now=`;
- `base_path=`;
- `timeout=`;
- `client=`.

`client` may be a synchronous requests-compatible object, such as a configured
`requests.Session` or a fake client used by tests.

## 17. Error model

| Exception | Typical cause | Start debugging at |
| --- | --- | --- |
| `SupplierConfigError` | Invalid registration source, undeclared response kind, malformed supplier config | settings, response vocabulary, top-level config |
| `DuplicateSupplierError` | Two configs use the same normalized supplier name | registration sources |
| `SupplierNotFoundError` | Facade lookup uses an unregistered supplier | settings and registry contents |
| `SupplierRequestError` | Missing variables, malformed request rule, HTTP/file failure, unsupported format, decoding failure | `transport.py`, runtime variables, raw body |
| `SupplierParseError` | Supplier-reported error, missing parser/mapping, wrong response shape | decoded response, `error`, parser JSONPath, mapping rule |
| converter/mapping exception | Supplier value violates application logic | source descriptor, one parsed record, mapping callable |

CatLAV does not automatically retry or fall back to another request. Retry,
fallback, cache freshness, persistence, and scheduling are application
policies.

## 18. Testing a new supplier

Do not use real supplier endpoints in unit tests.

Build the configuration vertically:

1. save a minimal decoded response sample;
2. test the parser JSONPath and transforms;
3. test source-field converters;
4. test the supplier-to-own mapping;
5. test request preparation with a fake HTTP client;
6. test file loading separately when used;
7. test a typical supplier-level error response;
8. run the real request only as an explicit smoke test.

A useful fake client needs only a synchronous `request()` method:

```python
class FakeResponse:
    def __init__(self, text: str) -> None:
        self.text = text
        self.content = text.encode("utf-8")

    def raise_for_status(self) -> None:
        return None


class FakeClient:
    def __init__(self, response: FakeResponse) -> None:
        self.response = response
        self.calls = []

    def request(self, method: str, url: str, **kwargs):
        self.calls.append((method, url, kwargs))
        return self.response
```

Then verify both the prepared request and the pipeline result:

```python
client = FakeClient(
    FakeResponse(
        '{"status":"success","products":'
        '[{"sku":"A-1","title":"Keyboard","brand":"Example",'
        '"net_price":"49.50","quantity":"3"}]}'
    )
)

products = catlav.fetch_and_map(
    "example_supplier",
    RequestId.daily_price,
    variables=variables,
    client=client,
)

assert client.calls[0][0] == "GET"
assert products[0]["part_number"] == "A-1"
assert products[0]["price"] == 49.5
```

Also assert that the original decoded supplier records are unchanged after
mapping.

## 19. Configuration checklist

Before considering a supplier configuration complete:

1. The supplier package exports `supplier_config`.
2. `supplier_config["name"]` is stable and unique.
3. Every request ID names exactly one complete transport rule.
4. Every request declares an application-owned response kind.
5. Request IDs and response kinds are treated as independent names.
6. Credentials and private endpoints are runtime placeholders.
7. All external placeholders are listed in `required_variables`.
8. `response_format` matches the real body or file content.
9. Parser JSONPath expressions are tested against minimal samples.
10. Parsed catalog items are dictionaries.
11. `FieldSpec.key` matches its descriptor mapping key.
12. Source converters handle the supplier's actual missing/blank values.
13. Mapping callables produce every required own catalog field.
14. Supplier-level error bodies are covered when applicable.
15. Unit tests use fake HTTP or offline replay.
16. Real web smoke tests remain explicit and separate.

## 20. Further reference

This document is the task-oriented starting point for configuration authors.
The repository also contains focused reference material:

- [configuration contract](docs/configuration.md);
- [application setup and registration](docs/application-setup.md);
- [adding a supplier](docs/adding-supplier.md);
- [data flow and error stages](docs/data-flow.md);
- [terminology](docs/glossary.md);
- [debugging, dumps, and replay](docs/debugging.md);
- [offline executable examples](examples/README.md).
