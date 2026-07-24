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

See [ARCHITECTURE.md](ARCHITECTURE.md) for the dependency boundary and
migration plan.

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

Application-level dependencies may include:

- `python-dotenv` for loading credentials from a local `.env` file;
- `truststore` when `requests` must use the operating system certificate store.

## Full Path In An Application

Low-level code can use the engine at three levels:

1. `fetch_response()` - download and decode the supplier response.
2. `fetch_and_parse_response()` - download and extract supplier products/groups.
3. `fetch_catalog_to_own()` - download, parse, and convert a product catalog to own format.

Example:

```python
from catlav import (
    fetch_and_parse_response,
    fetch_catalog_to_own,
    fetch_response,
)
from application.settings import catlav

secrets = {
    "erc_email": "...",
    "erc_pass": "...",
}

config = catlav.config("erc")
raw_data = fetch_response("cat", config, variables=secrets)
supplier_products = fetch_and_parse_response("cat", config, variables=secrets)
own_products = fetch_catalog_to_own(config, variables=secrets)
```

Normally application code uses the configured facade:

```python
from application.settings import catlav

own_products = catlav.fetch_catalog(
    "erc",
    variables=secrets,
)
```

`catlav/engine.py` is the engine. It knows how to:

- prepare and execute configured HTTP requests;
- decode JSON and XML responses;
- check supplier error responses;
- extract `cat` and `grp` data using JSONPath;
- run configured transforms;
- convert parsed supplier products to the own product format when the supplier config provides that mapping.

`application/supplier_config/` contains data and supplier-specific rules.

## Transport Configuration

Each supplier package defines its transport rules in:

```text
application/supplier_config/<supplier>/transport.py
```

The module exports one `REQUESTS` mapping. Its keys are request types understood
by the application and by `fetch_response()`:

| Request type | Intended data |
| --- | --- |
| `cat` | product catalog |
| `grp` | category/group catalog |
| `cur` | supplier currency rates |
| `ext` | additional product data |

Only configure request types that the supplier actually supports. The names
`cat` and `grp` also correspond to parser sections in `supplier_config`.
Additional transport-only names such as `cur` and `ext` may be downloaded and
decoded with `fetch_response()` without having a product parser.

### Request Rule Fields

Each value in `REQUESTS` is one request rule:

| Field | Required | Meaning |
| --- | --- | --- |
| `source` | no | Data source. Currently only `"http"` is supported; it is also the default. |
| `method` | no | HTTP method. Defaults to `"GET"` and is normalized to uppercase. |
| `url` | yes | Endpoint URL. May contain `{variable}` placeholders. |
| `response_format` | no | How to decode the response: `"json"` (default), `"xml"`, `"text"`, or `"bytes"`. |
| `params` | no | Query-string parameters passed to `requests`. |
| `data` | no | Form data, text, bytes, or another request body passed as `data=`. |
| `json` | no | JSON-compatible body passed as `json=`. Use either `data` or `json` for one request. |
| `headers` | no | HTTP headers passed to `requests`. |
| `required_variables` | no | Names that must be present and non-empty in the runtime `variables` mapping. |
| `prepare_variables` | no | Callable for values calculated at request time. |
| `timeout` | no | Request timeout in seconds. Defaults to 120 in the engine. |

At present, `params`, `data`, `json`, and `headers` are the supported
`requests.request()` keyword arguments. Add engine support deliberately before
putting other transport options into a supplier config.

### Simple Request Template

Use placeholders when credentials or other values are supplied by the
application:

```python
REQUESTS = {
    "cat": {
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

Placeholders are recursively replaced in strings inside `url`, `params`,
`data`, `json`, and `headers`. Missing placeholders produce
`SupplierRequestError`, so every external placeholder should normally be
listed in `required_variables`.

The application supplies the values at runtime:

```python
data = fetch_response(
    "cat",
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
    from catlav import RequestContext


def prepare_catalog_variables(context: RequestContext) -> Mapping[str, Any]:
    token = str(context.variables["supplier_token"])
    warehouse = context.warehouse or "MAIN"
    signature = make_signature(token, context.now)

    return {
        "warehouse": warehouse,
        "signature": signature,
    }


REQUESTS = {
    "cat": {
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

`prepare_variables` receives a `RequestContext`:

| Attribute | Source |
| --- | --- |
| `variables` | Runtime mapping passed through `variables=` |
| `warehouse` | Optional value passed through `warehouse=` |
| `now` | Optional timestamp passed through `now=`, primarily useful for deterministic tests |

The callable must return a mapping. Its values are merged with runtime
variables and may then be referenced by placeholders. Required runtime
variables are checked before the callable is invoked.

Keep ordinary request data in `REQUESTS`. Use a function only for values that
really must be calculated.

### Execution And Decoding

`fetch_response()` performs a configured request in this order:

1. Find `supplier_config["requests"][rq_typ]`.
2. Validate `required_variables`.
3. Run `prepare_variables`, when configured.
4. Replace placeholders and build the request.
5. Call `client.request(...)`, or `requests.request(...)` by default.
6. Call `response.raise_for_status()`.
7. Decode the body according to `response_format`.

Transport, HTTP status, and decoding failures are wrapped in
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
    "cat",
    supplier_config,
    variables=secrets,
    client=session,
)
```

### TLS Certificates

TLS policy belongs to the application environment rather than to an individual
supplier config. Do not put `verify=False` into transport rules.

On systems where HTTPS is inspected by an antivirus or corporate proxy, the
application can make `requests` use the operating system certificate store
before importing code that performs requests:

```python
import truststore

truststore.inject_into_ssl()

from catlav import fetch_catalog_to_own
```

Another application may instead pass a configured `requests.Session` through
`client=`. This keeps environment-specific certificate policy out of reusable
supplier configurations.

### Transport Checklist

Before considering a new transport complete, verify:

1. Every supported request type has the correct method and URL.
2. Credentials appear only as placeholder names and in `required_variables`.
3. Query parameters use `params`; request bodies use `data` or `json`.
4. `response_format` matches the real response body.
5. Dynamic values are isolated in a small `prepare_variables` function.
6. The timeout is suitable for the expected catalog size.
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

The application declares its configuration package folders in:

```text
application/settings.py
```

`CatLAVSettings` discovers immediate child packages that export
`supplier_config`. The library itself does not know any supplier names.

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

7. No manual registry edit is needed when the package is inside a folder named
   by `CatLAVSettings.supplier_packages`.
8. Add samples under `application/samples/` and extend the tests.

## Credentials

Supplier configs contain only credential variable names and templates. The
application is responsible for reading `.env`, environment variables, or
another secret store and passing a mapping through `variables=`.

Current required variables:

| Supplier | Request | Variables |
| --- | --- | --- |
| ERC | `cat`, `grp`, `cur` | `erc_email`, `erc_pass` |
| MTI | `cat` | `mti_id`, `mti_key`; optional `mti_warehouse` |
| MTI | `grp` | `mti_categories_key` |
| MUK | `cat`, `grp`, `cur` | `muk_sid` |
| ASB | `cat`, `ext` | `asbis_user`, `asbis_pass` |

Example with `python-dotenv` in application code:

```python
from dotenv import dotenv_values
from application.settings import catlav

secrets = dotenv_values(".env")
own_products = catlav.fetch_catalog(
    "erc",
    variables=secrets,
)
```

## Live Web Smoke Test

`application/web_smoke_test.py` calls every web request currently declared by
the four application suppliers:

- ASB: `cat`, `ext`;
- ERC: `cat`, `cur`, `grp`;
- MTI: `cat`, `grp`;
- MUK: `cat`, `cur`, `grp`.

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
python -m application.web_smoke_test --only erc.cat --only mti.grp

# Override all request timeouts
python -m application.web_smoke_test --timeout 300

# Use Windows/system certificates (for example with HTTPS inspection)
python -m application.web_smoke_test --system-trust

# Stop on the first problem
python -m application.web_smoke_test --fail-fast
```

Catalog responses are parsed and converted to the application own format;
group responses are parsed into group rows. Transport-only `cur` and `ext`
responses are decoded, checked for supplier errors, and required to be
non-empty. The script never prints request variables and redacts loaded secret
values from error messages.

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
