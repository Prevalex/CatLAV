"""Run the complete CatLAV pipeline from a temporary JSON file."""

from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from catlav import RequestRule, fetch_and_map_response

from .catalog_model import ResponseKind, SAMPLE_RESPONSE, make_supplier_config


def load_catalog(path: Path) -> list[dict[str, object]]:
    """Load, parse, type-convert, and map one JSON catalog without network I/O."""
    requests: dict[str, RequestRule] = {
        "daily_price": {
            "response_kind": ResponseKind.catalog,
            "source": "file",
            "path": "{catalog_path}",
            "response_format": "json",
            "required_variables": ("catalog_path",),
            "open_options": {"encoding": "utf-8"},
        },
    }
    config = make_supplier_config(requests)
    return fetch_and_map_response(
        "daily_price",
        config,
        variables={"catalog_path": path},
    )


def main() -> None:
    """Create sample input, execute the file pipeline, and print mapped records."""
    with TemporaryDirectory(prefix="catlav-example-") as directory:
        path = Path(directory) / "catalog.json"
        path.write_text(
            json.dumps(SAMPLE_RESPONSE, ensure_ascii=False),
            encoding="utf-8",
        )
        products = load_catalog(path)
    print(json.dumps(products, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
