from __future__ import annotations

import json
from pathlib import Path

from examples.catalog_model import EXPECTED_PRODUCTS, SAMPLE_RESPONSE
from examples.dumping_replay import capture_and_replay
from examples.fake_http_pipeline import fetch_catalog
from examples.file_pipeline import load_catalog


def test_file_example_runs_the_complete_pipeline(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(SAMPLE_RESPONSE), encoding="utf-8")

    assert load_catalog(path) == EXPECTED_PRODUCTS


def test_fake_http_example_exposes_the_prepared_request() -> None:
    products, call = fetch_catalog()

    assert products == EXPECTED_PRODUCTS
    assert call == {
        "method": "GET",
        "url": "https://supplier.example/api/catalog",
        "params": {"token": "example-secret"},
        "timeout": 30,
    }


def test_dumping_example_replays_without_a_second_http_request(
    tmp_path: Path,
) -> None:
    online, replay, artifacts = capture_and_replay(tmp_path)

    assert online == replay == EXPECTED_PRODUCTS
    assert artifacts == (
        "example.catalog.decoded.json",
        "example.catalog.dmp",
        "example.catalog.response.json",
        "example.catalog.rq.json",
    )
    request_dump = json.loads(
        (tmp_path / "example.catalog.rq.json").read_text(encoding="utf-8")
    )
    assert request_dump["params"]["token"] == "***"

