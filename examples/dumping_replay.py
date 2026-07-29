"""Capture a fake HTTP response and replay its decoded artifact from a file."""

from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from catlav import DumpingClient, RequestRule, fetch_and_map_response

from .catalog_model import ResponseKind, make_supplier_config
from .fake_http_pipeline import FakeClient


def capture_and_replay(
    directory: Path,
) -> tuple[list[dict[str, object]], list[dict[str, object]], tuple[str, ...]]:
    """Return online/replayed products and names of the generated artifacts."""
    online_requests: dict[str, RequestRule] = {
        "daily_price": {
            "response_kind": ResponseKind.catalog,
            "source": "http",
            "method": "GET",
            "url": "https://supplier.example/api/catalog",
            "response_format": "json",
            "params": {"token": "{supplier_token}"},
            "required_variables": ("supplier_token",),
        },
    }
    online_config = make_supplier_config(online_requests)
    secrets = {"supplier_token": "example-secret"}

    with DumpingClient(
        directory,
        "example.catalog",
        client=FakeClient(),
        mask=True,
        secrets=secrets,
    ) as client:
        online_products = fetch_and_map_response(
            "daily_price",
            online_config,
            variables=secrets,
            client=client,
        )
        decoded_path = client.decoded_path

    if decoded_path is None:
        raise RuntimeError("DumpingClient did not create a decoded artifact.")

    replay_requests: dict[str, RequestRule] = {
        "saved_price": {
            "response_kind": ResponseKind.catalog,
            "source": "file",
            "path": decoded_path,
            "response_format": "json",
            "open_options": {"encoding": "utf-8"},
        },
    }
    replay_products = fetch_and_map_response(
        "saved_price",
        make_supplier_config(replay_requests),
    )
    artifacts = tuple(sorted(path.name for path in directory.iterdir()))
    return online_products, replay_products, artifacts


def main() -> None:
    """Capture, replay, and print proof that both paths produce equal records."""
    with TemporaryDirectory(prefix="catlav-dump-example-") as directory:
        online, replay, artifacts = capture_and_replay(Path(directory))
        result = {
            "same_result": online == replay,
            "products": replay,
            "artifacts": artifacts,
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
