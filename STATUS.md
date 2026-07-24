# Status

Date: 2026-07-24

CatLAV is now split into an installable library and a temporary application.

## Library

`catlav/` contains:

- the shared HTTP/file loading, decoding, parsing, and conversion engine;
- reusable field descriptors and converters;
- general catalog helpers and utilities;
- `SupplierRegistry` for application-owned config discovery;
- `CatLAVSettings` and the `CatLAV` supplier-name facade.
- optional `DumpingClient` request/raw-response/decoded-response capture.

The package is described by `pyproject.toml` and can be installed with:

```powershell
python -m pip install -e .
```

Only `catlav*` packages are included in the distribution. In particular,
`application/` is not installed as part of the library.

Configured file sources support JSON, XML, text, bytes, CSV list/dict records,
and XLSX list/dict records. Excel support is available through the optional
`xlsx` dependency extra.

Transport request IDs are application-defined. Each request declares one of
the current semantic response kinds: `catalog`, `groups`, `currency`, or
`extended`. Product/group parser schemas live under `supplier_config["parsers"]`;
request IDs never imply a response kind.

## Temporary application

`application/` owns:

- its `OwnKey` target schema;
- ASB, ERC, MTI, and MUK transport/schema/mapping configs;
- parsing samples and the full local smoke check;
- declarative setup in `application/settings.py`.

The setup registers the `application.supplier_config` package. Immediate child
packages that export `supplier_config` are discovered automatically.

## Verification

Run:

```powershell
python -m pip install -e .
python -m application
python -m application.smoke_test
python -m pytest
python -m mypy catlav tests\test_file_sources.py --ignore-missing-imports
```

The detailed dependency rules and completed migration checklist are in
`ARCHITECTURE.md`.
