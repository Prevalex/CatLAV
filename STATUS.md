# Status

Date: 2026-07-20

CatLAV is now split into an installable library and a temporary application.

## Library

`catlav/` contains:

- the shared HTTP, decoding, parsing, and conversion engine;
- reusable field descriptors and converters;
- general catalog helpers and utilities;
- `SupplierRegistry` for application-owned config discovery;
- `CatLAVSettings` and the `CatLAV` supplier-name facade.

The package is described by `pyproject.toml` and can be installed with:

```powershell
python -m pip install -e .
```

Only `catlav*` packages are included in the distribution. In particular,
`application/` is not installed as part of the library.

## Temporary application

`application/` owns:

- its `OwnKey` target schema;
- ASB, ERC, MTI, and MUK transport/schema/mapping configs;
- parsing samples and the full legacy smoke check;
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
```

The detailed dependency rules and completed migration checklist are in
`ARCHITECTURE.md`.
