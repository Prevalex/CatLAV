# CatLAV TODO: apply the target descriptor after mapping

## Problem

`map_records()` currently applies converters from `source_descriptor`, then
executes the mapping callables and returns the mapped dictionaries. The
application-owned `own_descriptor` describes the target schema but is not used
by the mapping pipeline.

This leaves target conversion and validation to every consuming application
and weakens the stability guarantee expected from CatLAV mapped output.

## Required change

Extend the mapping contract so each mapping rule supplies a target descriptor,
for example `target_descriptor: own_descriptor`, and execute the pipeline in
this order:

```text
parsed supplier records
-> source_descriptor conversion
-> configured mapping
-> target_descriptor conversion
-> target key/type validation
-> mapped records returned to the application
```

The implementation must remain generic. `catlav/` must not import application
schemas, `OwnKey`, or supplier-specific code.

## Semantic requirements

- A required field means that its key must exist in the mapped record.
- Nullable and optional are different concepts. A required key may legitimately
  contain `None` when its target type and converter permit it.
- Apply the target field converter before validating the resulting type.
- Validate the converted value against `FieldSpec.typ`, including type tuples
  such as `(int, NoneType)`.
- Do not collapse `None` into `0`, an empty string, or `False` unless the
  configured target converter explicitly defines that policy.
- Do not mutate parsed supplier records or mapping dictionaries.
- Report the response kind, record index, target field, and underlying cause
  when target conversion or validation fails.
- `FieldSpec.txt` remains descriptive metadata and must not affect conversion.

## Configuration migration

Update every mapping rule in application configs, examples, scaffold output,
and tests to declare its target descriptor. Treat this as an intentional mapping
contract change; if a compatibility period is needed, make the temporary
absence of `target_descriptor` explicit and documented rather than silently
skipping target validation forever.

For the ReCat own schema, `WarrTerm` is the reference nullable case:

```python
FieldSpec(
    OwnKey.WarrTerm,
    (int, NoneType),
    to_int_none,
    xl_cell_type_int,
    "Warranty term; null means unknown or not applicable",
)
```

## Acceptance criteria

- `fetch_and_map()` and `parse_and_map()` return records conforming to the
  configured target descriptor.
- A missing required target key fails with record and field context.
- A nullable target value survives mapping and conversion as `None`.
- Invalid non-null target data fails during target conversion or type checking.
- Existing source conversion, input immutability, file/HTTP parity, and custom
  response-kind behavior remain covered by tests.
- Documentation for `MappingRule`, configuration, data flow, scaffold output,
  and the fetch/parse/map code tour reflects the target conversion stage.
