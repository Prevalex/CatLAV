from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from catlav import (
    DumpingClient,
    SupplierRequestError,
    fetch_and_parse_response,
    fetch_response,
)


class FakeResponse:
    def __init__(
        self,
        content: bytes,
        *,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.content = content
        self.text = content.decode("utf-8")
        self.status_code = 200
        self.url = "https://supplier.test/catalog"
        self.headers = headers or {}
        self.encoding = "utf-8"
        self.request: Any | None = None

    def raise_for_status(self) -> None:
        return None


class FakeClient:
    def __init__(self, response: FakeResponse) -> None:
        self.response = response
        self.calls: list[tuple[str, str, dict[str, Any]]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> FakeResponse:
        self.calls.append((method, url, kwargs))
        return self.response


class ErrorResponse(FakeResponse):
    def __init__(self, content: bytes) -> None:
        super().__init__(content)
        self.status_code = 503

    def raise_for_status(self) -> None:
        raise RuntimeError("503 Service Unavailable")


def http_config() -> dict[str, Any]:
    return {
        "name": "fixture",
        "parsers": {
            "catalog": {
                "kind": "items",
                "path": "$.products[*]",
            },
        },
        "requests": {
            "catalog": {
                "response_kind": "catalog",
                "source": "http",
                "method": "POST",
                "url": "https://supplier.test/catalog?api_key={api_key}",
                "response_format": "json",
                "data": {
                    "Email": "{email}",
                    "Pass": "{password}",
                },
                "headers": {
                    "Authorization": "Bearer {api_key}",
                },
                "required_variables": ("api_key", "email", "password"),
            },
        },
    }


def test_dumping_client_records_and_masks_request_response_and_decoded(
    tmp_path: Path,
) -> None:
    variables = {
        "api_key": "api-secret",
        "email": "user@example.test",
        "password": "password-secret",
    }
    response_data = {
        "products": [{"code": "A-1", "name": "Alpha"}],
        "token": "response-secret",
    }
    response = FakeResponse(
        json.dumps(response_data).encode(),
        headers={
            "Content-Type": "application/json",
            "Set-Cookie": "session=response-secret",
        },
    )
    response.request = SimpleNamespace(
        method="POST",
        url="https://supplier.test/catalog?api_key=api-secret",
        headers={
            "Authorization": "Bearer api-secret",
            "Cookie": "session=response-secret",
        },
        body="password=password-secret",
    )
    dumping_client = DumpingClient(
        tmp_path,
        "fixture.catalog",
        client=FakeClient(response),
        mask=True,
        secrets=variables,
    )

    result = fetch_response(
        "catalog",
        http_config(),
        variables=variables,
        client=dumping_client,
    )

    assert result == response_data
    request_dump = json.loads(dumping_client.request_path.read_text())
    assert request_dump["url"].endswith("api_key=***")
    assert request_dump["data"] == {
        "Email": "***",
        "Pass": "***",
    }
    assert request_dump["headers"]["Authorization"] == "***"
    assert request_dump["sent"]["url"].endswith("api_key=***")
    assert request_dump["sent"]["headers"]["Cookie"] == "***"
    assert request_dump["sent"]["body"] == "password=***"

    response_metadata = json.loads(
        dumping_client.response_metadata_path.read_text()
    )
    assert response_metadata["headers"]["Set-Cookie"] == "***"
    assert b"response-secret" not in dumping_client.response_path.read_bytes()

    assert dumping_client.decoded_path == (
        tmp_path / "fixture.catalog.decoded.json"
    )
    decoded_dump = json.loads(dumping_client.decoded_path.read_text())
    assert decoded_dump == {
        "products": [{"code": "A-1", "name": "Alpha"}],
        "token": "***",
    }


def test_decoded_json_dump_can_be_replayed_as_file_source(
    tmp_path: Path,
) -> None:
    response_data = {
        "products": [{"code": "A-1"}, {"code": "B-2"}],
    }
    response = FakeResponse(json.dumps(response_data).encode())
    dumping_client = DumpingClient(
        tmp_path,
        "fixture.catalog",
        client=FakeClient(response),
    )
    online_config = {
        "name": "fixture",
        "parsers": {
            "catalog": {"kind": "items", "path": "$.products[*]"},
        },
        "requests": {
            "catalog": {
                "response_kind": "catalog",
                "source": "http",
                "url": "https://supplier.test/catalog",
                "response_format": "json",
            },
        },
    }
    assert fetch_and_parse_response(
        "catalog",
        online_config,
        client=dumping_client,
    ) == [{"code": "A-1"}, {"code": "B-2"}]

    replay_config = {
        "name": "fixture",
        "parsers": online_config["parsers"],
        "requests": {
            "catalog": {
                "response_kind": "catalog",
                "source": "file",
                "path": dumping_client.decoded_path,
                "response_format": "json",
            },
        },
    }

    assert fetch_and_parse_response("catalog", replay_config) == [
        {"code": "A-1"},
        {"code": "B-2"},
    ]


def test_masking_can_be_disabled(tmp_path: Path) -> None:
    response_data = {"token": "response-secret"}
    response = FakeResponse(
        json.dumps(response_data).encode(),
        headers={"Set-Cookie": "session=response-secret"},
    )
    variables = {
        "api_key": "api-secret",
        "email": "user@example.test",
        "password": "password-secret",
    }
    dumping_client = DumpingClient(
        tmp_path,
        "fixture.catalog",
        client=FakeClient(response),
        mask=False,
        secrets=variables,
    )

    fetch_response(
        "catalog",
        http_config(),
        variables=variables,
        client=dumping_client,
    )

    request_dump = json.loads(dumping_client.request_path.read_text())
    assert request_dump["data"]["Pass"] == "password-secret"
    assert request_dump["headers"]["Authorization"] == "Bearer api-secret"
    assert b"response-secret" in dumping_client.response_path.read_bytes()
    assert dumping_client.decoded_path is not None
    assert json.loads(dumping_client.decoded_path.read_text()) == response_data


def test_text_and_bytes_get_replayable_decoded_extensions(
    tmp_path: Path,
) -> None:
    text_client = DumpingClient(
        tmp_path,
        "fixture.text",
        client=FakeClient(FakeResponse("Привіт".encode())),
    )
    text_config = {
        "name": "fixture",
        "requests": {
            "extended": {
                "response_kind": "extended",
                "source": "http",
                "url": "https://supplier.test/text",
                "response_format": "text",
            },
        },
    }
    assert fetch_response("extended", text_config, client=text_client) == "Привіт"
    assert text_client.decoded_path == tmp_path / "fixture.text.decoded.txt"

    binary_response = FakeResponse(b"\x00\x01CatLAV")
    binary_client = DumpingClient(
        tmp_path,
        "fixture.binary",
        client=FakeClient(binary_response),
    )
    binary_config = {
        "name": "fixture",
        "requests": {
            "extended": {
                "response_kind": "extended",
                "source": "http",
                "url": "https://supplier.test/binary",
                "response_format": "bytes",
            },
        },
    }
    assert fetch_response(
        "extended",
        binary_config,
        client=binary_client,
    ) == b"\x00\x01CatLAV"
    assert binary_client.decoded_path == tmp_path / "fixture.binary.decoded.bin"


def test_http_error_still_keeps_raw_response_dump(tmp_path: Path) -> None:
    dumping_client = DumpingClient(
        tmp_path,
        "fixture.error",
        client=FakeClient(ErrorResponse(b'{"error": "temporarily unavailable"}')),
    )
    config = {
        "name": "fixture",
        "requests": {
            "extended": {
                "response_kind": "extended",
                "source": "http",
                "url": "https://supplier.test/error",
                "response_format": "json",
            },
        },
    }

    with pytest.raises(SupplierRequestError, match="503 Service Unavailable"):
        fetch_response("extended", config, client=dumping_client)

    assert dumping_client.response_path.read_bytes() == (
        b'{"error": "temporarily unavailable"}'
    )
    assert dumping_client.decoded_path is None


def test_overwrite_false_rejects_existing_dump_before_request(
    tmp_path: Path,
) -> None:
    existing = tmp_path / "fixture.catalog.rq.json"
    existing.write_text("keep me", encoding="utf-8")
    fake_client = FakeClient(FakeResponse(b"{}"))
    dumping_client = DumpingClient(
        tmp_path,
        "fixture.catalog",
        client=fake_client,
        overwrite=False,
    )

    with pytest.raises(FileExistsError, match="уже существует"):
        dumping_client.request("GET", "https://supplier.test/catalog")

    assert existing.read_text(encoding="utf-8") == "keep me"
    assert fake_client.calls == []
