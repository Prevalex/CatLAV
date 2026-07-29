# CatLAV: Catalogs via Local As View

CatLAV is an installable Python library for working with external supplier catalogs using the
**Local As View (LAV)** approach. Each supplier keeps its own transport,
response structure, field definitions, and conversion rules. Shared engine
code uses those rules to expose supplier data in one local `own` catalog
format.

The repository currently contains two deliberately separate layers:

- `catlav/` — the reusable library installed by `pip`;
- `application/` — a temporary application that owns the ERC, MTI, MUK, and
  ASB configurations while the library API stabilizes.

Install the library locally in editable mode:

```powershell
python -m pip install -e .
```

Run the safe application entry point (it only lists configured suppliers):

```powershell
python -m application
```

Start with [PROJECT_MAP.md](PROJECT_MAP.md) for a short navigation guide.
See [docs/data-flow.md](docs/data-flow.md) for the execution pipeline,
[docs/glossary.md](docs/glossary.md) for precise project terminology, and
[ARCHITECTURE.md](ARCHITECTURE.md) for the dependency boundary and migration
plan.

The full catalog path is:

```text
supplier endpoint
    -> decoded JSON/XML
    -> supplier product/group records
    -> validated supplier products
    -> local own-catalog view
```

The library separates supplier-specific knowledge from shared execution logic.
Adding a supplier should normally mean adding one application configuration
package, not adding branches to the engine.

Runtime dependencies used by the engine:

- `python-jsonpath`
- `requests`
- `xmltodict`

Optional library dependencies:

- `openpyxl` through the `xlsx` extra for Excel sources.

Application-level dependencies may include:

- `python-dotenv` for loading credentials from a local `.env` file;
- `truststore` when `requests` must use the operating system certificate store.

## Full Path In An Application

Low-level code can use the engine at three levels:

1. `fetch_response()` - download and decode the supplier response.
2. `fetch_and_parse_response()` - download and run the configured parser.
3. `fetch_and_map_response()` - download, parse, and run the configured mapping.

Example:

```python
from catlav import (
    fetch_and_map_response,
    fetch_and_parse_response,
    fetch_response,
)
from application.settings import catlav

secrets = {
    "erc_email": "...",
    "erc_pass": "...",
}

config = catlav.config("erc")
raw_data = fetch_response("catalog", config, variables=secrets)
supplier_products = fetch_and_parse_response(
    "catalog",
    config,
    variables=secrets,
)
own_products = fetch_and_map_response(
    "catalog",
    config,
    variables=secrets,
)
```

Normally application code uses the configured facade:

```python
from application.settings import catlav

own_products = catlav.fetch_and_map(
    "erc",
    "catalog",
    variables=secrets,
)
```

`catlav/engine.py` is the engine. It knows how to:

- prepare and execute configured HTTP requests;
- decode JSON and XML responses;
- check supplier error responses;
- select parser and mapping stages by `response_kind`;
- extract configured records using JSONPath;
- run configured transforms;
- map parsed records when the supplier config provides that stage.

`application/supplier_config/` contains data and supplier-specific rules.

## Transport Configuration

Each supplier package defines its transport rules in:

```text
application/supplier_config/<supplier>/transport.py
```

The module exports one `REQUESTS` mapping. Its keys are application-defined
request IDs. CatLAV does not assign meaning to those keys; each rule declares
its semantic result through `response_kind`.

The temporary application uses descriptive request IDs:

| Request ID | `response_kind` | Intended data |
| --- | --- | --- |
| `catalog` | `catalog` | product catalog |
| `groups` | `groups` | category/group taxonomy |
| `currency` | `currency` | supplier currency rates |
| `extended` | `extended` | additional product data |

An application may instead use IDs such as `daily_price`,
`category_taxonomy`, or `rates`. The request ID selects a transport rule;
the required `response_kind` links that request to optional parser and mapping
stages in the supplier config.

### Request Rule Fields

Each value in `REQUESTS` is one request rule:

CatLAV exports the `RequestRule` `TypedDict` for IDE assistance and optional
static checking. Supplier configs can declare
`REQUESTS: dict[str, RequestRule]`; runtime validation remains authoritative
for configs loaded dynamically.

| Field | Required | Meaning |
| --- | --- | --- |
| `response_kind` | yes | Semantic result: `"catalog"`, `"groups"`, `"currency"`, or `"extended"`. |
| `source` | no | Data source: `"http"` (default) or `"file"`. |
| `method` | HTTP only | HTTP method. Defaults to `"GET"` and is normalized to uppercase. |
| `url` | HTTP | Endpoint URL. For file sources it is accepted as a compatibility alias for `path`. |
| `path` | file | File name as `str` or `pathlib.Path`. May contain `{variable}` placeholders. |
| `response_format` | no | How to decode data. Defaults to `"json"`; see [Response Formats](#response-formats). |
| `params` | no | Query-string parameters passed to `requests`. |
| `data` | no | Form data, text, bytes, or another request body passed as `data=`. |
| `json` | no | JSON-compatible body passed as `json=`. Use either `data` or `json` for one request. |
| `headers` | no | HTTP headers passed to `requests`. |
| `base_path` | file | Base directory for a relative `path`; the runtime `base_path=` argument takes precedence. |
| `open_options` | file | Keyword arguments for `Path.open()`, for example `encoding`, `errors`, or `newline`. |
| `reader_options` | no | Keyword arguments for the JSON, XML, or CSV decoder. |
| `load_options` | XLSX | Keyword arguments for `openpyxl.load_workbook()`. Defaults include `data_only=True` and `read_only=True`. |
| `sheet_name` | XLSX | Worksheet name (`str`) or zero-based worksheet index (`int`). The active sheet is the default. |
| `header_row` | `xlsx_dict` | One-based header row number. Defaults to `1`. |
| `skip_blank_rows` | XLSX | Skip completely blank rows. Defaults to `True`. |
| `required_variables` | no | Names that must be present and non-empty in the runtime `variables` mapping. |
| `prepare_variables` | no | Callable for values calculated at request time. |
| `timeout` | HTTP only | Request timeout in seconds. Defaults to 120 in the engine. |

At present, `params`, `data`, `json`, and `headers` are the supported
`requests.request()` keyword arguments. Add engine support deliberately before
putting other transport options into a supplier config.

### Request IDs And Response Kinds

Request IDs select transport rules:

```python
raw_data = fetch_response("daily_price", supplier_config)
```

`response_kind` is a semantic key, not an engine mode. All four current kinds
are equal from the engine's perspective. The requested API level determines
which configured stages are required:

- `fetch_response()` requires only a request rule;
- `fetch_and_parse_response()` additionally requires
  `parsers[response_kind]`;
- `fetch_and_map_response()` additionally requires
  `mappings[response_kind]`.

The catalog-oriented `fetch_catalog_to_own()` and facade helpers remain
temporary compatibility wrappers. Their docstrings define the migration and
removal condition; new code should use the generic APIs.

Parser schemas are independent from request IDs:

```python
supplier_config = {
    "name": SUPPLIER_NAME,
    "parsers": {
        "catalog": {
            "kind": "items",
            "path": "$.products[*]",
        },
        "groups": {
            "kind": "groups",
            "path": "$.categories[*]",
            "transform": {...},
        },
    },
    "mappings": {
        "catalog": {
            "source_descriptor": supplier_descriptor,
            "mapping": supplier_to_own,
        },
    },
    "requests": REQUESTS,
}
```

Every request rule must declare `response_kind`. Parser and mapping stages are
optional, are keyed by that semantic kind, and are never keyed by request ID.
For example, an `extended` response may use the same `"items"` parser
implementation and field-mapping mechanism as a catalog.

CatLAV exports `MappingRule` for IDE assistance. Supplier configs may annotate
a separate `MAPPINGS: dict[ResponseKind, MappingRule]` before placing it under
the top-level `"mappings"` key.

### Simple Request Template

Use placeholders when credentials or other values are supplied by the
application:

```python
REQUESTS = {
    "supplier_price": {
        "response_kind": "catalog",
        "source": "http",
        "method": "GET",
        "url": "https://supplier.example/api/catalog",
        "response_format": "json",
        "params": {
            "login": "{supplier_login}",
            "token": "{supplier_token}",
        },
        "headers": {
            "Accept": "application/json",
        },
        "required_variables": (
            "supplier_login",
            "supplier_token",
        ),
        "timeout": 120,
    },
}
```

Placeholders are recursively replaced in strings throughout the request rule,
including `url`, `path`, options, request bodies, and headers. Missing
placeholders produce `SupplierRequestError`, so every external placeholder
should normally be listed in `required_variables`.

The application supplies the values at runtime:

```python
data = fetch_response(
    "supplier_price",
    supplier_config,
    variables={
        "supplier_login": "...",
        "supplier_token": "...",
    },
)
```

Credentials and other secrets must not be stored in `transport.py`.

### Calculated Request Values

Use `prepare_variables` when the request needs a timestamp, signature,
warehouse-dependent value, or another calculated field:

```python
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Mapping

if TYPE_CHECKING:
    from catlav import RequestContext, RequestRule


def prepare_catalog_variables(context: RequestContext) -> Mapping[str, Any]:
    token = str(context.variables["supplier_token"])
    warehouse = context.warehouse or "MAIN"
    signature = make_signature(token, context.now)

    return {
        "warehouse": warehouse,
        "signature": signature,
    }


REQUESTS: dict[str, RequestRule] = {
    "catalog": {
        "response_kind": "catalog",
        "method": "POST",
        "url": "https://supplier.example/api/catalog",
        "response_format": "xml",
        "data": (
            "<request>"
            "<warehouse>{warehouse}</warehouse>"
            "<signature>{signature}</signature>"
            "</request>"
        ),
        "headers": {"Content-Type": "application/xml; charset=utf-8"},
        "required_variables": ("supplier_token",),
        "prepare_variables": prepare_catalog_variables,
        "timeout": 120,
    },
}
```

The `TYPE_CHECKING` block only makes `RequestContext` and `RequestRule` visible
to static type checkers and IDEs. It does not control when the request is built.
Because the module enables postponed annotations with
`from __future__ import annotations`, the import is not needed while the
application is running.

`RequestContext` is a runtime value container, not a credential or command-line
loader. The application reads those external sources and passes their values to
`fetch_response()` through `variables=`, `warehouse=`, `now=`, or `base_path=`.
Immediately before resolving the request rule, the engine creates the context
and passes it to the configured `prepare_variables` callable.

`prepare_variables` receives a `RequestContext`:

| Attribute | Source |
| --- | --- |
| `variables` | Runtime mapping passed through `variables=` |
| `warehouse` | Optional value passed through `warehouse=` |
| `now` | Optional timestamp passed through `now=`, primarily useful for deterministic tests |
| `base_path` | Optional base directory passed through `base_path=` for relative file sources |

The callable must return a mapping. Its values are merged with runtime
variables and may then be referenced by placeholders. Required runtime
variables are checked before the callable is invoked.

Keep ordinary request data in `REQUESTS`. Use a function only for values that
really must be calculated.

### Response Formats

HTTP and file sources use the same `response_format` names:

| Format | Result |
| --- | --- |
| `text` (alias `txt`) | `str` |
| `bytes` (alias `bin`) | `bytes` |
| `json` | JSON-compatible Python objects |
| `xml` | Dictionary/list structures produced by `xmltodict` |
| `csv_list` | `list[list[str]]` produced by `csv.reader` |
| `csv_dict` | `list[dict[str, str]]` produced by `csv.DictReader` |
| `xlsx_list` (alias `xlsx`) | Worksheet rows as `list[list[Any]]` |
| `xlsx_dict` | Worksheet rows as dictionaries using `header_row` |

`csv_dict` and `xlsx_dict` normally fit catalog parsing best because the CatLAV
product pipeline expects source records to be dictionaries. The list variants
are useful for group data and custom preprocessing.

Install XLSX support separately when it is needed:

```powershell
python -m pip install -e ".[xlsx]"
```

`data_only=True` reads values cached in the workbook; openpyxl does not
calculate formulas.

### File Sources

Simple JSON or XML file:

```python
from pathlib import Path

REQUESTS = {
    "catalog": {
        "response_kind": "catalog",
        "source": "file",
        "path": Path("catalogs/supplier.json"),
        "response_format": "json",
        "open_options": {"encoding": "utf-8"},
    },
}
```

CSV records:

```python
REQUESTS = {
    "catalog": {
        "response_kind": "catalog",
        "source": "file",
        "path": "{catalog_dir}/supplier.csv",
        "response_format": "csv_dict",
        "required_variables": ("catalog_dir",),
        "open_options": {
            "encoding": "utf-8-sig",
            "newline": "",
        },
        "reader_options": {
            "delimiter": ";",
        },
    },
}
```

Excel records:

```python
REQUESTS = {
    "catalog": {
        "response_kind": "catalog",
        "source": "file",
        "path": "{catalog_dir}/supplier.xlsx",
        "response_format": "xlsx_dict",
        "required_variables": ("catalog_dir",),
        "sheet_name": "Price",
        "header_row": 2,
        "load_options": {
            "data_only": True,
            "read_only": True,
        },
    },
}
```

Relative file names are resolved against the runtime `base_path=` argument,
then the configured `base_path`, and finally the current working directory:

```python
products = fetch_and_map_response(
    "catalog",
    supplier_config,
    base_path=Path("D:/catalogs"),
)
```

File open, decoding, missing-sheet, and malformed-header failures are wrapped
in `SupplierRequestError` with supplier and request context.

### Execution And Decoding

`fetch_response()` performs configured loading in this order:

1. Find `supplier_config["requests"][request_id]`.
2. Validate `required_variables`.
3. Run `prepare_variables`, when configured.
4. Replace placeholders and build the request.
5. Dispatch to the `http` or `file` source loader.
6. Read the response body or file.
7. Decode data according to `response_format`.

Transport, HTTP status, file I/O, and decoding failures are wrapped in
`SupplierRequestError`. Supplier errors encoded inside an otherwise successful
JSON/XML body are described separately by the top-level `error` parser config.
For example, ASB reports request failures through HTTP, while ERC, MTI, and MUK
can also return structured error bodies.

The `timeout=` argument passed to `fetch_response()` overrides the configured
timeout. A requests-compatible client or `requests.Session` can be supplied
through `client=` for connection pooling, tests, proxies, or custom TLS policy:

```python
import requests

session = requests.Session()
data = fetch_response(
    "catalog",
    supplier_config,
    variables=secrets,
    client=session,
)
```

### Diagnostic Dumps And Offline Replay

`DumpingClient` wraps any requests-compatible synchronous client and records a
request, the raw HTTP response, response metadata, and the value decoded by
CatLAV:

```python
from pathlib import Path

import requests

from catlav import DumpingClient, fetch_response


variables = {
    "mti_id": "...",
    "mti_key": "...",
}

with requests.Session() as session:
    client = DumpingClient(
        Path("dumps"),
        "mti.catalog",
        client=session,
        mask=True,
        secrets=variables,
    )
    data = fetch_response(
        "catalog",
        supplier_config,
        variables=variables,
        client=client,
    )
```

This creates:

```text
dumps/
├── mti.catalog.rq.json
├── mti.catalog.dmp
├── mti.catalog.response.json
└── mti.catalog.decoded.json
```

- `.rq.json` contains CatLAV's prepared method, URL, headers, parameters, body,
  and timeout; when the response exposes its sent request, the file also
  contains the actual URL, headers, cookies, and body under `sent`;
- `.dmp` contains the response body captured before CatLAV decoding;
- `.response.json` contains status, URL, headers, encoding, and replay metadata;
- `.decoded.json`, `.decoded.txt`, or `.decoded.bin` contains the value returned
  by the CatLAV decoder.

When no wrapped `client` is supplied, `DumpingClient` creates and owns a
`requests.Session`:

```python
with DumpingClient(
    Path("dumps"),
    "mti.catalog",
    mask=True,
    secrets=variables,
) as client:
    data = fetch_response(
        "catalog",
        supplier_config,
        variables=variables,
        client=client,
    )
```

Masking is enabled by default. Common credential and cookie fields are replaced
with `"***"`. Values supplied through `secrets` are also removed from strings,
URLs, request bodies, raw text responses, and decoded files. Use `mask=False`
only when an exact unmodified capture is required:

```python
client = DumpingClient(
    Path("dumps"),
    "mti.catalog",
    mask=False,
)
```

Masking is a safety aid, not a guarantee that arbitrary supplier-specific
secrets can never appear in a dump. Diagnostic directories should remain
outside version control; the repository ignores directories named `dumps`.
Existing files with the same prefix are replaced by default. Pass
`overwrite=False` to fail before the HTTP request instead.

The decoded JSON can be replayed without an HTTP request:

```python
REPLAY_REQUESTS = {
    "catalog": {
        "response_kind": "catalog",
        "source": "file",
        "path": Path("dumps/mti.catalog.decoded.json"),
        "response_format": "json",
    },
}
```

Use the same `parsers`, descriptor, and mapping as the online supplier config,
but replace its `requests` mapping with `REPLAY_REQUESTS`. Alternatively, the
raw `.dmp` can be used as a file source with the original response format, for
example `"xml"`.

### TLS Certificates

TLS policy belongs to the application environment rather than to an individual
supplier config. Do not put `verify=False` into transport rules.

On systems where HTTPS is inspected by an antivirus or corporate proxy, the
application can make `requests` use the operating system certificate store
before importing code that performs requests:

```python
import truststore

truststore.inject_into_ssl()

from catlav import fetch_and_map_response
```

Another application may instead pass a configured `requests.Session` through
`client=`. This keeps environment-specific certificate policy out of reusable
supplier configurations.

### Transport Checklist

Before considering a new transport complete, verify:

1. Every request has the correct `response_kind`, source, and URL/path.
2. Credentials appear only as placeholder names and in `required_variables`.
3. Query parameters use `params`; request bodies use `data` or `json`.
4. `response_format` matches the real response body.
5. Dynamic values are isolated in a small `prepare_variables` function.
6. HTTP timeouts and file encodings are suitable for the data source.
7. A fake-client test checks the prepared method, URL, parameters/body, and headers.
8. A sample error response is covered when the supplier returns structured errors.
9. One real request is tested from the target application environment.

## Config Layout

Shared own-catalog definitions live in:

```text
application/supplier_config/common.py
```

One supplier should normally have one public config package:

```text
application/supplier_config/erc/
application/supplier_config/mti/
application/supplier_config/muk/
application/supplier_config/asb/
```

Supplier packages use this layout:

```text
application/supplier_config/<supplier>/
  __init__.py   # public config assembly and exports
  schema.py     # supplier key enum, field specs, descriptor
  mapping.py    # supplier -> own-catalog mapping
  helpers.py    # optional supplier-specific helper functions and constants
  transport.py  # request URLs, methods, formats, templates, credentials names
```

The application declares its importable Python configuration package names in:

```text
application/settings.py
```

### Application Startup And Supplier Registration

The application starts by creating settings and one `CatLAV` facade, normally
in its own `settings.py`:

```python
from catlav import CatLAV, CatLAVSettings


settings = CatLAVSettings(
    supplier_packages=("application.supplier_config",),
)
catlav = CatLAV(settings)
```

`CatLAV(settings)` is the point at which registration happens. Its constructor
creates an in-memory `SupplierRegistry` and processes the configured sources
synchronously. It does not search the filesystem globally, contact suppliers,
or maintain a persistent registry.

For each entry in `supplier_packages`, CatLAV:

1. imports the explicitly named parent package;
2. enumerates its immediate child packages, without recursive discovery;
3. imports each child package;
4. registers the exported `supplier_config`, when present, under the normalized
   value of `supplier_config["name"]`.

For the current application, importing `application.settings` therefore turns:

```text
application.supplier_config.asb  → registry["asb"]
application.supplier_config.erc  → registry["erc"]
application.supplier_config.mti  → registry["mti"]
application.supplier_config.muk  → registry["muk"]
```

After that import, the facade is ready to use:

```python
from application.settings import catlav

data = catlav.fetch("erc", "currency", variables=secrets)
```

Use `supplier_modules` for explicitly named standalone modules instead of
discovering every child of a shared package. Each module must directly export
`supplier_config`:

```python
settings = CatLAVSettings(
    supplier_modules=(
        "my_application.erc_config",
        "my_application.mti_config",
    ),
)
catlav = CatLAV(settings)
```

Both settings can be combined: `supplier_packages` discovers a group of child
packages, while `supplier_modules` imports only the exact module paths listed.
Duplicate normalized supplier names raise `DuplicateSupplierError`.

Tests or applications that already have config objects can bypass import-based
discovery and build the registry explicitly:

```python
from catlav import CatLAV, SupplierRegistry


registry = SupplierRegistry().register(supplier_config)
catlav = CatLAV(registry=registry)
```

The library itself never hard-codes supplier names; the application chooses
all registration sources.

## Adding A Supplier

1. Generate the initial package with `tools/codegen.py`, or create
   `application/supplier_config/<supplier>/` manually.
2. Add or review `schema.py` with the supplier tag, key enum, and source descriptor:

```python
SUPPLIER_NAME = "supplier"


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
5. Add configured requests in `transport.py`. For a simple JSON endpoint:

```python
REQUESTS = {
    "supplier_price": {
        "response_kind": "catalog",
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
at runtime, such as the MTI timestamp/signature. See
[Transport Configuration](#transport-configuration) for the complete contract,
examples, TLS policy, and test checklist.

6. Add the supplier response config in `__init__.py`:

```python
from .mapping import supplier_to_own
from .schema import SUPPLIER_NAME, supplier_descriptor
from .transport import REQUESTS

supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {...},
    "parsers": {
        "catalog": {
            "kind": "items",
            "path": "$.path.to.products[*]",
        },
        "groups": {
            "kind": "groups",
            "path": "$.path.to.groups[*]",
            "transform": {...},
        },
    },
    "mappings": {
        "catalog": {
            "source_descriptor": supplier_descriptor,
            "mapping": supplier_to_own,
        },
    },
    "requests": REQUESTS,
}
```

7. No manual registry edit is needed when the supplier package is an immediate
   child of a package listed in `CatLAVSettings.supplier_packages`; see
   [Application Startup And Supplier Registration](#application-startup-and-supplier-registration).
8. Add samples under `application/samples/` and extend the tests.

## Credentials

Supplier configs contain only credential variable names and templates. The
application is responsible for reading `.env`, environment variables, or
another secret store and passing a mapping through `variables=`.

Current required variables:

| Supplier | Request | Variables |
| --- | --- | --- |
| ERC | `catalog`, `groups`, `currency` | `erc_email`, `erc_pass` |
| MTI | `catalog` | `mti_id`, `mti_key`; optional `mti_warehouse` |
| MTI | `groups` | `mti_categories_key` |
| MUK | `catalog`, `groups`, `currency` | `muk_sid` |
| ASB | `catalog` | `asbis_user`, `asbis_pass` |

Example with `python-dotenv` in application code:

```python
from dotenv import dotenv_values
from application.settings import catlav

secrets = dotenv_values(".env")
own_products = catlav.fetch_and_map(
    "erc",
    "catalog",
    variables=secrets,
)
```

## Live Web Smoke Test

`application/web_smoke_test.py` calls every web request currently declared by
the four application suppliers:

- ASB: `catalog` (`extended` can be enabled in its transport config);
- ERC: `catalog`, `currency`, `groups`;
- MTI: `catalog`, `groups`;
- MUK: `catalog`, `currency`, `groups`.

Install the application-only helpers and create a credentials file:

```powershell
python -m pip install -r application\requirements.txt
Copy-Item application\.env.example application\.env
```

Fill `application/.env`, then run all requests sequentially:

```powershell
python -m application.web_smoke_test
```

For a credentials file in another location:

```powershell
python -m application.web_smoke_test --env-file D:\path\to\.env
```

Useful options:

```powershell
# One or several selected requests
python -m application.web_smoke_test --only erc.catalog --only mti.groups

# Override all request timeouts
python -m application.web_smoke_test --timeout 300

# Use Windows/system certificates (for example with HTTPS inspection)
python -m application.web_smoke_test --system-trust

# Stop on the first problem
python -m application.web_smoke_test --fail-fast
```

Catalog responses are parsed and converted to the application own format;
group responses are parsed into group rows. Transport-only `currency` and
`extended` responses are decoded, checked for supplier errors, and required
to be non-empty. The script never prints request variables and redacts loaded
secret values from error messages.

## Generating A Supplier Package

`tools/codegen.py` can generate the first version of a supplier package from a
JSON file that is already a product list, or from an object with a `prod_list`
key:

```powershell
python tools\codegen.py --tag mti --input path\to\products.json --out application\supplier_config
```

The generated package is created as `application/supplier_config/<tag>/`. Tags are
normalized to lowercase, so `--tag MTI`, `--tag Mti`, and `--tag mti` all create
`application/supplier_config/mti/`. It includes `__init__.py`, `schema.py`, `mapping.py`,
and a request stub in `transport.py`. Existing package files are not overwritten
unless `--force` is passed.

String values such as `0` / `1` are inferred as integers by default. If a field
should be treated as boolean, pass its source key explicitly:

```powershell
python tools\codegen.py --tag erc --input path\to\products.json --out application\supplier_config --bool-fields monitor,stock
```

## Notes

- Use `StrEnum` keys (`OwnKey.PartNum`, `SupplierKey.code`) instead of raw strings or `.key` access.
- Keep runtime code independent from private helper libraries such as `alib`;
  shared conversions live in `catlav/converters.py`.
- Keep simple field mappings in `supplier_to_own` dictionaries.
- Move non-trivial business rules into named functions, then reference those functions from the mapping.
- Internal supplier modules should not import their package `__init__.py`; import from sibling modules such as `.schema` and `.helpers`.
- Use `helpers.py` rather than `aux.py`, because `AUX` is a reserved filename on Windows.
- Keep TLS, proxy, retry, persistence, backup, and scheduling policy in application code.
- Describe supplier errors in the top-level `error` config only when the supplier encodes them inside a successful response body.
- Keep saving, backups, and output folder policy in application code; fetch functions return Python data.
