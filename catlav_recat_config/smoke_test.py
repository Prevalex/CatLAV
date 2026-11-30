"""Small smoke tests for supplier parsing and own-catalog conversion."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from catlav_recat_config.catalog_config.request_ids import RequestId
from catlav_recat_config.catalog_config.response_kinds import ResponseKind
from catlav_recat_config.runtime import catlav
from catlav import (
    SupplierParseError,
    SupplierRequestError,
    fetch_and_map_response,
    fetch_response,
    get_response_kind,
    parse_and_map_response,
    parse_response,
)

SAMPLE_DIR = Path(__file__).with_name("samples")
# Registry exposes read-only mappings; the low-level smoke APIs accept dictionaries.
supplier_configs = {name: dict(config) for name, config in catlav.suppliers.items()}

TEST_CASES = [
    ("erc", RequestId.catalog),
    ("erc", RequestId.groups),
    ("mti", RequestId.catalog),
    ("mti", RequestId.groups),
    ("muk", RequestId.catalog),
    ("muk", RequestId.groups),
    ("asb", RequestId.catalog),
]


ERROR_CASES = [
    ("erc", RequestId.catalog, "erc.err.in.json"),
    ("mti", RequestId.catalog, "mti.err.in.json"),
    ("muk", RequestId.catalog, "muk.err.in.json"),
]

CONVERSION_CASES = ["erc", "mti", "muk", "asb"]


class FakeResponse:
    def __init__(self, text: str, content: bytes | None = None):
        self.text = text
        self.content = content if content is not None else text.encode("utf-8")

    def raise_for_status(self) -> None:
        return None


class FakeClient:
    def __init__(self, response: FakeResponse):
        self.response = response
        self.calls: list[tuple[str, str, dict[str, Any]]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> FakeResponse:
        self.calls.append((method, url, kwargs))
        return self.response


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

    for supplier_name, request_id in TEST_CASES:
        config = supplier_configs[supplier_name]
        source_path = SAMPLE_DIR / Path(f"{supplier_name}.{request_id}.in.json")
        expected_path = SAMPLE_DIR / Path(f"{supplier_name}.{request_id}.out.json")

        data = load_json_file(source_path)
        parsed = parse_response(
            data,
            get_response_kind(request_id, config),
            config,
        )

        if not expected_path.exists():
            print(
                f"{supplier_name}.{request_id}: "
                f"parsed {len(parsed)}, no expected file"
            )
            continue

        expected = load_json_file(expected_path)
        if parsed == expected:
            print(f"{supplier_name}.{request_id}: OK ({len(parsed)})")
        else:
            failures += 1
            print(
                f"{supplier_name}.{request_id}: FAIL "
                f"parsed={len(parsed)} expected={len(expected)}"
            )

    return failures


def run_error_cases() -> int:
    failures = 0

    for supplier_name, request_id, filename in ERROR_CASES:
        config = supplier_configs[supplier_name]
        data = load_json_file(SAMPLE_DIR / Path(filename))

        try:
            parse_response(
                data,
                get_response_kind(request_id, config),
                config,
            )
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
        data = load_json_file(
            SAMPLE_DIR / Path(f"{supplier_name}.catalog.in.json")
        )
        products = parse_and_map_response(data, ResponseKind.catalog, config)

        if products:
            print(f"{supplier_name}.own: OK ({len(products)})")
        else:
            failures += 1
            print(f"{supplier_name}.own: FAIL no converted products")

    return failures


def run_transport_cases() -> int:
    failures = 0

    erc_data = load_json_file(SAMPLE_DIR / "erc.catalog.in.json")
    erc_client = FakeClient(FakeResponse(json.dumps(erc_data, ensure_ascii=False)))
    erc_products = fetch_and_map_response(
        RequestId.catalog,
        supplier_configs["erc"],
        variables={
            "erc_email": "user@example.test",
            "erc_pass": "secret",
            "erc_catalog_url": "https://supplier.example/erc/catalog",
        },
        client=erc_client,
    )
    method, erc_url, kwargs = erc_client.calls[0]
    if (
        len(erc_products) == 10
        and method == "POST"
        and erc_url == "https://supplier.example/erc/catalog"
        and kwargs["data"]["Infotype"] == 6
        and kwargs["data"]["Email"] == "user@example.test"
    ):
        print("erc.fetch: OK")
    else:
        failures += 1
        print("erc.fetch: FAIL")

    mti_client = FakeClient(FakeResponse("<response><status>1</status></response>"))
    mti_data = fetch_response(
        RequestId.catalog,
        supplier_configs["mti"],
        variables={
            "mti_id": "123",
            "mti_key": "key",
            "mti_catalog_url": "https://supplier.example/mti/catalog",
        },
        warehouse="W300",
        now=datetime(2026, 7, 18, 12, 34, 56),
        client=mti_client,
    )
    method, mti_url, kwargs = mti_client.calls[0]
    request_body = kwargs["data"]
    if (
        method == "POST"
        and mti_url == "https://supplier.example/mti/catalog"
        and mti_data["response"]["status"] == "1"
        and "<time>2026.07.18 12:34:56</time>" in request_body
        and "<company>123</company>" in request_body
        and "<store_id>W300</store_id>" in request_body
        and "<signature>" in request_body
    ):
        print("mti.fetch: OK")
    else:
        failures += 1
        print("mti.fetch: FAIL")

    asb_client = FakeClient(FakeResponse("<CONTENT><PRICES /></CONTENT>"))
    asb_data = fetch_response(
        RequestId.catalog,
        supplier_configs["asb"],
        variables={
            "asbis_user": "user",
            "asbis_pass": "pass",
            "asb_catalog_url": "https://supplier.example/asb/catalog",
        },
        client=asb_client,
    )
    method, asb_url, kwargs = asb_client.calls[0]
    if (
        method == "GET"
        and asb_url == "https://supplier.example/asb/catalog"
        and "CONTENT" in asb_data
        and kwargs["params"]["USERNAME"] == "user"
        and kwargs["params"]["PASSWORD"] == "pass"
    ):
        print("asb.fetch: OK")
    else:
        failures += 1
        print("asb.fetch: FAIL")

    muk_client = FakeClient(FakeResponse("[]"))
    muk_data = fetch_response(
        RequestId.catalog,
        supplier_configs["muk"],
        variables={
            "muk_sid": "session-id",
            "muk_catalog_url": (
                "https://supplier.example/{muk_sid}/JSON/PRICE"
            ),
        },
        client=muk_client,
    )
    method, url, _ = muk_client.calls[0]
    if method == "POST" and muk_data == [] and "/session-id/JSON/PRICE" in url:
        print("muk.fetch: OK")
    else:
        failures += 1
        print("muk.fetch: FAIL")

    try:
        fetch_response(
            RequestId.catalog,
            supplier_configs["muk"],
            client=FakeClient(FakeResponse("[]")),
        )
    except SupplierRequestError:
        print("missing.credentials: OK")
    else:
        failures += 1
        print("missing.credentials: FAIL expected SupplierRequestError")

    return failures


def main() -> int:
    failures = run_parse_cases()
    failures += run_error_cases()
    failures += run_conversion_cases()
    failures += run_transport_cases()

    if failures:
        print(f"Failures: {failures}")
        return 1

    print("All supplier parser checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
