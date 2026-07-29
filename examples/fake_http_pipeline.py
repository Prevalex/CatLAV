"""Run the complete CatLAV HTTP pipeline through an in-memory fake client."""

from __future__ import annotations

import json
from typing import Any

from catlav import RequestRule, fetch_and_map_response

from .catalog_model import ResponseKind, SAMPLE_RESPONSE, make_supplier_config


class FakeResponse:
    """Minimal successful response implementing the CatLAV HTTP contract."""

    def __init__(self, data: Any) -> None:
        self.content = json.dumps(data).encode("utf-8")
        self.text = self.content.decode("utf-8")
        self.status_code = 200
        self.url = "https://supplier.example/api/catalog"
        self.headers = {"Content-Type": "application/json"}
        self.encoding = "utf-8"

    def raise_for_status(self) -> None:
        """Model a successful HTTP status."""


class FakeClient:
    """Record one requests-compatible call and return a predefined response."""

    def __init__(self, data: Any = SAMPLE_RESPONSE) -> None:
        self.response = FakeResponse(data)
        self.calls: list[dict[str, Any]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> FakeResponse:
        """Capture the prepared request without performing network I/O."""
        self.calls.append({"method": method, "url": url, **kwargs})
        return self.response


def fetch_catalog() -> tuple[list[dict[str, object]], dict[str, Any]]:
    """Execute a placeholder-based HTTP rule and return products plus the call."""
    requests: dict[str, RequestRule] = {
        "daily_price": {
            "response_kind": ResponseKind.catalog,
            "source": "http",
            "method": "GET",
            "url": "https://supplier.example/api/catalog",
            "response_format": "json",
            "params": {"token": "{supplier_token}"},
            "required_variables": ("supplier_token",),
            "timeout": 30,
        },
    }
    client = FakeClient()
    products = fetch_and_map_response(
        "daily_price",
        make_supplier_config(requests),
        variables={"supplier_token": "example-secret"},
        client=client,
    )
    return products, client.calls[0]


def main() -> None:
    """Execute the fake HTTP pipeline and print its mapped result."""
    products, _call = fetch_catalog()
    print(json.dumps(products, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
