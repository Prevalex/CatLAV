"""Small smoke tests for supplier parsing and own-catalog conversion."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from supplier import SupplierParseError, parse_catalog_to_own, parse_response
from supplier_config import supplier_configs

SAMPLE_DIR = Path(r'samples')

TEST_CASES = [
    ("erc", "cat"),
    ("erc", "grp"),
    ("mti", "cat"),
    ("mti", "grp"),
    ("muk", "cat"),
    ("muk", "grp"),
    ("asb", "cat"),
]


ERROR_CASES = [
    ("erc", "cat", "erc.err.in.json"),
    ("mti", "cat", "mti.err.in.json"),
    ("muk", "cat", "muk.err.in.json"),
]

CONVERSION_CASES = ["erc", "mti", "muk", "asb"]


def _remove_trailing_commas(text: str) -> str:
    """Load helper for local samples that contain trailing commas."""
    result: list[str] = []
    in_string = False
    escaped = False
    index = 0

    while index < len(text):
        char = text[index]

        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            index += 1
            continue

        if char == ",":
            lookahead = index + 1
            while lookahead < len(text) and text[lookahead] in " \t\r\n":
                lookahead += 1
            if lookahead < len(text) and text[lookahead] in "]}":
                index += 1
                continue

        result.append(char)
        index += 1

    return "".join(result)


def load_json_file(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return json.loads(_remove_trailing_commas(text))


def run_parse_cases() -> int:
    failures = 0

    for supplier_name, rq_typ in TEST_CASES:
        config = supplier_configs[supplier_name]
        source_path = SAMPLE_DIR / Path(f"{supplier_name}.{rq_typ}.in.json")
        expected_path = SAMPLE_DIR / Path(f"{supplier_name}.{rq_typ}.out.json")

        data = load_json_file(source_path)
        parsed = parse_response(data, rq_typ, config)

        if not expected_path.exists():
            print(f"{supplier_name}.{rq_typ}: parsed {len(parsed)}, no expected file")
            continue

        expected = load_json_file(expected_path)
        if parsed == expected:
            print(f"{supplier_name}.{rq_typ}: OK ({len(parsed)})")
        else:
            failures += 1
            print(f"{supplier_name}.{rq_typ}: FAIL parsed={len(parsed)} expected={len(expected)}")

    return failures


def run_error_cases() -> int:
    failures = 0

    for supplier_name, rq_typ, filename in ERROR_CASES:
        config = supplier_configs[supplier_name]
        data = load_json_file(SAMPLE_DIR / Path(filename))

        try:
            parse_response(data, rq_typ, config)
        except SupplierParseError as exc:
            print(f"{supplier_name}.err: OK ({exc})")
        else:
            failures += 1
            print(f"{supplier_name}.err: FAIL expected SupplierParseError")

    return failures


def run_conversion_cases() -> int:
    failures = 0

    for supplier_name in CONVERSION_CASES:
        config = supplier_configs[supplier_name]
        data = load_json_file(SAMPLE_DIR / Path(f"{supplier_name}.cat.in.json"))
        products = parse_catalog_to_own(data, config)

        if products:
            print(f"{supplier_name}.own: OK ({len(products)})")
        else:
            failures += 1
            print(f"{supplier_name}.own: FAIL no converted products")

    return failures


def main() -> int:
    failures = run_parse_cases()
    failures += run_error_cases()
    failures += run_conversion_cases()

    if failures:
        print(f"Failures: {failures}")
        return 1

    print("All supplier parser checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
