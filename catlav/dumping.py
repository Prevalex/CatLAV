"""Diagnostic HTTP client that records requests and responses to files."""

from __future__ import annotations

import base64
import json
import re
from collections.abc import Iterable, Mapping
from datetime import date, datetime, time
from enum import Enum
from pathlib import Path
from typing import Any
from urllib.parse import quote, quote_plus


_SENSITIVE_KEYS = frozenset({
    "api_key",
    "apikey",
    "authorization",
    "cookie",
    "pass",
    "passwd",
    "password",
    "proxy_authorization",
    "secret",
    "set_cookie",
    "signature",
    "token",
})
_SENSITIVE_NAME_PATTERN = (
    r"api[_-]?key|authorization|cookie|pass(?:word|wd)?|"
    r"proxy[_-]?authorization|secret|set[_-]?cookie|signature|token"
)
_JSON_SECRET_RE = re.compile(
    rf'(?P<prefix>["\'](?:{_SENSITIVE_NAME_PATTERN})["\']\s*:\s*["\'])'
    r"(?P<value>[^\"']*)",
    flags=re.IGNORECASE,
)
_XML_SECRET_RE = re.compile(
    rf"(?P<open><(?P<tag>{_SENSITIVE_NAME_PATTERN})\b[^>]*>)"
    r"(?P<value>.*?)"
    r"(?P<close></(?P=tag)\s*>)",
    flags=re.IGNORECASE | re.DOTALL,
)
_QUERY_SECRET_RE = re.compile(
    rf"(?P<prefix>(?:[?&]|^)(?:{_SENSITIVE_NAME_PATTERN})=)"
    r"(?P<value>[^&#\s]+)",
    flags=re.IGNORECASE,
)


def _normalized_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).lower()).strip("_")


def _is_sensitive_key(value: Any) -> bool:
    key = _normalized_key(value)
    return any(
        key == sensitive or key.endswith(f"_{sensitive}")
        for sensitive in _SENSITIVE_KEYS
    )


def _secret_values(
    values: Mapping[str, Any] | Iterable[Any] | None,
) -> tuple[str, ...]:
    if values is None:
        return ()
    source = values.values() if isinstance(values, Mapping) else values
    secrets = {
        str(value)
        for value in source
        if value not in (None, "")
    }
    variants = set(secrets)
    for secret in secrets:
        variants.add(quote(secret, safe=""))
        variants.add(quote_plus(secret, safe=""))
    return tuple(sorted(variants, key=len, reverse=True))


def _redact_text(value: str, secrets: tuple[str, ...]) -> str:
    result = value
    for secret in secrets:
        result = result.replace(secret, "***")
    result = _JSON_SECRET_RE.sub(r"\g<prefix>***", result)
    result = _XML_SECRET_RE.sub(r"\g<open>***\g<close>", result)
    return _QUERY_SECRET_RE.sub(r"\g<prefix>***", result)


def _redact_value(value: Any, secrets: tuple[str, ...]) -> Any:
    if isinstance(value, Mapping):
        return {
            str(key): (
                "***"
                if _is_sensitive_key(key)
                else _redact_value(item, secrets)
            )
            for key, item in value.items()
        }
    if isinstance(value, tuple):
        return [_redact_value(item, secrets) for item in value]
    if isinstance(value, list):
        return [_redact_value(item, secrets) for item in value]
    if isinstance(value, str):
        return _redact_text(value, secrets)
    if isinstance(value, bytes):
        return _redact_bytes(value, secrets)
    if value is not None and str(value) in secrets:
        return "***"
    return value


def _redact_bytes(value: bytes, secrets: tuple[str, ...]) -> bytes:
    result = value
    for secret in secrets:
        result = result.replace(secret.encode("utf-8"), b"***")
    return result


def _redact_body(value: bytes, secrets: tuple[str, ...]) -> bytes:
    try:
        text = value.decode("utf-8")
    except UnicodeDecodeError:
        return _redact_bytes(value, secrets)
    return _redact_text(text, secrets).encode("utf-8")


def _json_safe(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_json_safe(item) for item in value]
    if isinstance(value, bytes):
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError:
            return {
                "__type__": "bytes",
                "base64": base64.b64encode(value).decode("ascii"),
            }
    if isinstance(value, (Path, date, datetime, time, Enum)):
        return str(value)
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    return repr(value)


class DumpingClient:
    """Wrap a synchronous HTTP client and save diagnostic request/response files.

    Args:
        path: Directory in which dump files are created.
        prefix: File prefix, for example ``"mti.catalog"``.
        client: Wrapped requests-compatible client. When omitted, a private
            ``requests.Session`` is created and owned by this instance.
        mask: Mask common credential fields and values before writing. UTF-8
            response bodies are inspected as text; binary bodies can only have
            known values from ``secrets`` replaced.
        secrets: Secret values, or a mapping whose values are secret.
        overwrite: Allow a later request to replace files with the same prefix.

    Raises:
        ValueError: If ``prefix`` is empty or contains a path.
        ImportError: If no client is supplied and ``requests`` is unavailable.

    Construction does not create files. Each request writes into ``path`` and
    may replace artifacts with the same prefix. Masking is a safety aid, not a
    guarantee that dumps contain no supplier-specific secrets.
    """

    def __init__(
        self,
        path: str | Path,
        prefix: str,
        *,
        client: Any | None = None,
        mask: bool = True,
        secrets: Mapping[str, Any] | Iterable[Any] | None = None,
        overwrite: bool = True,
    ) -> None:
        if not prefix or Path(prefix).name != prefix:
            raise ValueError("prefix должен быть непустым именем без пути.")

        self.path = Path(path).expanduser()
        self.prefix = prefix
        self.mask = mask
        self.secrets = _secret_values(secrets)
        self.overwrite = overwrite
        self.decoded_path: Path | None = None
        self._response_metadata: dict[str, Any] = {}
        self._owns_client = client is None

        if client is None:
            import requests

            client = requests.Session()
        self.client = client

    @property
    def request_path(self) -> Path:
        """Path of the prepared/sent request JSON artifact."""
        return self.path / f"{self.prefix}.rq.json"

    @property
    def response_path(self) -> Path:
        """Path of the raw response-body artifact."""
        return self.path / f"{self.prefix}.dmp"

    @property
    def response_metadata_path(self) -> Path:
        """Path of the response and CatLAV decoding metadata artifact."""
        return self.path / f"{self.prefix}.response.json"

    def _prepare_path(self) -> None:
        self.path.mkdir(parents=True, exist_ok=True)

    def _artifact_paths(self) -> tuple[Path, ...]:
        return (
            self.request_path,
            self.response_path,
            self.response_metadata_path,
            self.path / f"{self.prefix}.decoded.json",
            self.path / f"{self.prefix}.decoded.txt",
            self.path / f"{self.prefix}.decoded.bin",
        )

    def _begin_capture(self) -> None:
        self._prepare_path()
        existing = [path for path in self._artifact_paths() if path.exists()]
        if existing and not self.overwrite:
            raise FileExistsError(
                f"Файл дампа уже существует: {existing[0]}"
            )
        for path in existing:
            path.unlink()
        self.decoded_path = None
        self._response_metadata = {}

    def _write_json(self, path: Path, value: Any) -> None:
        self._prepare_path()
        path.write_text(
            json.dumps(
                _json_safe(value),
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    def _masked(self, value: Any) -> Any:
        if not self.mask:
            return value
        return _redact_value(value, self.secrets)

    def request(self, method: str, url: str, **kwargs: Any) -> Any:
        """Record and delegate one requests-compatible synchronous call.

        Args:
            method: Prepared HTTP method.
            url: Prepared URL.
            **kwargs: Request options forwarded unchanged to the wrapped client.

        Returns:
            The wrapped client's response object.

        Raises:
            FileExistsError: If artifacts exist and ``overwrite`` is false.
            OSError: If diagnostic files cannot be created or written.
            Exception: The wrapped client's request exception is propagated.

        The request artifact is written before delegation. Raw body and
        metadata are written after a response is returned; HTTP status checking
        remains the caller's responsibility.
        """
        self._begin_capture()
        request_dump = {
            "method": method,
            "url": url,
            **kwargs,
        }
        self._write_json(self.request_path, self._masked(request_dump))

        response = self.client.request(method, url, **kwargs)
        sent_request = getattr(response, "request", None)
        if sent_request is not None:
            request_dump["sent"] = {
                "method": getattr(sent_request, "method", method),
                "url": str(getattr(sent_request, "url", url)),
                "headers": dict(getattr(sent_request, "headers", {})),
                "body": getattr(
                    sent_request,
                    "body",
                    getattr(sent_request, "content", None),
                ),
            }
            self._write_json(
                self.request_path,
                self._masked(request_dump),
            )

        content = bytes(response.content)
        if self.mask:
            content = _redact_body(content, self.secrets)
        self._prepare_path()
        self.response_path.write_bytes(content)

        self._response_metadata = {
            "status_code": getattr(response, "status_code", None),
            "url": str(getattr(response, "url", url)),
            "headers": dict(getattr(response, "headers", {})),
            "encoding": getattr(response, "encoding", None),
        }
        self._write_json(
            self.response_metadata_path,
            self._masked(self._response_metadata),
        )
        return response

    def record_decoded(
        self,
        data: Any,
        *,
        response_format: str,
        supplier_name: str,
        request_id: str,
    ) -> Path:
        """Save a decoded value and add CatLAV metadata to the capture.

        Args:
            data: Value produced by the CatLAV decoder.
            response_format: Normalized format used for decoding.
            supplier_name: Supplier label written to metadata.
            request_id: Application request ID written to metadata.

        Returns:
            Path of the created JSON, text, or binary decoded artifact.

        Raises:
            OSError: If the artifact or metadata cannot be written.

        The value is masked before writing when enabled. ``decoded_path`` is
        updated to the returned path.
        """
        value = self._masked(data)

        if isinstance(value, bytes):
            path = self.path / f"{self.prefix}.decoded.bin"
            decoded_response_format = "bytes"
            self._prepare_path()
            path.write_bytes(value)
        elif isinstance(value, str):
            path = self.path / f"{self.prefix}.decoded.txt"
            decoded_response_format = "text"
            self._prepare_path()
            path.write_text(value, encoding="utf-8")
        else:
            path = self.path / f"{self.prefix}.decoded.json"
            decoded_response_format = "json"
            self._write_json(path, value)

        self.decoded_path = path
        self._response_metadata.update({
            "catlav": {
                "supplier": supplier_name,
                "request_id": request_id,
                "response_format": response_format,
                "decoded_file": path.name,
                "decoded_response_format": decoded_response_format,
            },
        })
        self._write_json(
            self.response_metadata_path,
            self._masked(self._response_metadata),
        )
        return path

    def close(self) -> None:
        """Close only a client created and owned by this wrapper.

        A client supplied by the application is deliberately left open.
        """
        if self._owns_client:
            self.client.close()

    def __enter__(self) -> DumpingClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


__all__ = ["DumpingClient"]
