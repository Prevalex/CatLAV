# Status

Date: 2026-05-25

## Goal

Rewrite external supplier response parsing with a data-first approach:

- supplier-specific paths and transforms live in config data;
- shared parsing logic lives in one generic module;
- later this will become the input layer for LAV (Local as View) processing.

## Current State

The new generic layer is implemented:

- `supplier.py` - generic parser with `parse_response(data, rq_typ, supplier_config)`.
- `supplier_config.py` - supplier configs for ERC, MTI, MUK, ASB.
- `supplier_test.py` - smoke checks against local `*.in.json`, `*.out.json`, and `*.err.in.json` fixtures.

The older prototype modules are still present and useful as references:

- `jparser.py` - catalog-only parser prototype.
- `gparser.py` - group/category-only parser prototype.

## Supported Request Types

`parse_response()` currently supports:

- `rq_typ="cat"` - product catalog extraction.
- `rq_typ="grp"` - category/group extraction.

ASB currently supports only `cat`; its `grp` config is `None`.

## Supported Suppliers

ERC:

- `cat`: root list of product dictionaries.
- `grp`: categories from `$.Data[*]`; category IDs are split by `"."`.
- error response is detected through `IsError`.
- temporary `extra_rows` correction adds missing category:
  `["102", "13", "01", "03", "Офісні програми для дому / малого офісу"]`.

MTI:

- `cat`: products from `$.response.result.productgroup[*].products.product`.
- handles both product lists and single product dictionaries.
- `grp`: categories from `$.root.categorieslist.category[*]`.
- error response is detected through `$.response.status != "1"`.

MUK:

- `cat`: products from `$.TOVAR[*]`.
- `grp`: two-level category tree from `$.KOD1`.
- error response is a list of strings.

ASB:

- `cat`: products from `$.CONTENT.PRICES.PRICE[*]`.
- no JSON-level error schema; ASB request errors are expected to be handled at the requests layer.
- `grp`: not implemented.

## Verification

Run:

```powershell
python supplier_test.py
python -m py_compile supplier.py supplier_config.py supplier_test.py
```

Expected current result:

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

## Notes

- `mti.cat.out.json` was updated to match the shortened 10-product `mti.cat.in.json`.
- The ERC missing-category correction is currently hardcoded in `supplier_config.py`, but the intended future source is an external CSV corrections file.
- `supplier_test.py` includes a local JSON loader that tolerates trailing commas in sample files. The generic `supplier.py` expects already loaded Python data and does not read JSON text itself.

## Likely Next Steps

- Move correction rows such as ERC `extra_rows` from config constants to an external CSV loader.
- Decide whether to keep `jparser.py` and `gparser.py` as examples or retire them after the generic layer stabilizes.
- Add more supplier configs to `supplier_config.py`.
- Start the next layer: converting parsed supplier catalogs/categories toward LAV.
