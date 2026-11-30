"""
Generic supplier response loading, parsing, and record-mapping engine.

Supplier-specific request rules, response paths, error formats, field
descriptors, and mapping rules live in supplier config modules.
"""

from __future__ import annotations

import csv
import io
import json
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any, Callable, Literal, Mapping, Protocol, TypedDict, cast

import jsonpath
import xmltodict

from .context import MappingContext, MappingFunction
from .kinds import normalize_response_kind
from .utils import apply_cvt_dict_to_dicts, map_dic_to_dic


ResponseFormat = Literal[
    "json",
    "xml",
    "text",
    "bytes",
    "csv_dict",
    "csv_list",
    "xlsx_dict",
    "xlsx_list",
]

_FORMAT_ALIASES = {
    "txt": "text",
    "bin": "bytes",
    "xlsx": "xlsx_list",
}
_TEXT_FORMATS = {"json", "xml", "text", "csv_dict", "csv_list"}
_BINARY_FORMATS = {"bytes", "xlsx_dict", "xlsx_list"}
_RESPONSE_FORMATS = _TEXT_FORMATS | _BINARY_FORMATS

__all__ = [
    "MappingRule",
    "RequestContext",
    "RequestRule",
    "SupplierParseError",
    "SupplierRequestError",
    "fetch_and_map_response",
    "fetch_and_parse_response",
    "fetch_response",
    "get_response_kind",
    "map_records",
    "parse_and_map_response",
    "parse_response",
    "resolve_request_id",
    "validate_response",
]


class HttpResponse(Protocol):
    text: str
    content: bytes

    def raise_for_status(self) -> None: ...


class HttpClient(Protocol):
    def request(self, method: str, url: str, **kwargs: Any) -> HttpResponse: ...


class SupplierParseError(Exception):
    """Decoded supplier data cannot satisfy the configured processing contract.

    Raised for supplier-reported errors, missing or invalid parser/mapping
    rules, and decoded shapes that do not match those rules. Transport and
    decoding failures use :class:`SupplierRequestError` instead.
    """


class SupplierRequestError(Exception):
    """A configured request cannot be prepared, loaded, or decoded.

    Raised for invalid request rules, missing runtime variables, HTTP/file
    failures, unsupported sources or formats, and diagnostic recording errors.
    A supplier error encoded inside a successfully decoded body is normally a
    :class:`SupplierParseError`.
    """


def _normalize_response_kind(
    value: Any,
    *,
    error_type: type[SupplierRequestError] | type[SupplierParseError],
) -> str:
    try:
        return normalize_response_kind(value)
    except ValueError as exc:
        raise error_type(f"Некорректный response_kind {value!r}: {exc}") from exc


def _requests_config(
    supplier_config: Mapping[str, Any],
) -> Mapping[str, Any]:
    supplier_name = str(supplier_config.get("name", "supplier"))
    requests_config = supplier_config.get("requests")
    if not isinstance(requests_config, Mapping):
        raise SupplierRequestError(
            f"{supplier_name}: запросы поставщика не настроены."
        )
    return requests_config


def _request_config(
    request_id: str,
    supplier_config: Mapping[str, Any],
) -> Mapping[str, Any]:
    supplier_name = str(supplier_config.get("name", "supplier"))
    request_config = _requests_config(supplier_config).get(request_id)
    if request_config is None:
        raise SupplierRequestError(
            f"{supplier_name}: запрос {request_id!r} не настроен."
        )
    if not isinstance(request_config, Mapping):
        raise SupplierRequestError(
            f"{supplier_name}: конфигурация запроса {request_id!r} "
            "должна быть Mapping."
        )
    return request_config


def get_response_kind(
    request_id: str,
    supplier_config: Mapping[str, Any],
) -> str:
    """Return the normalized semantic kind declared by one request rule.

    Args:
        request_id: Application-defined key in ``supplier_config["requests"]``.
        supplier_config: Config containing a valid requests mapping.

    Returns:
        Canonical non-empty kind name declared by the application config.

    Raises:
        SupplierRequestError: If the requests mapping or selected rule is
            missing/invalid, or ``response_kind`` is absent or malformed.

    This lookup performs no I/O and does not mutate the config.
    """
    request_config = _request_config(request_id, supplier_config)
    configured_kind = request_config.get("response_kind")
    if configured_kind is None:
        raise SupplierRequestError(
            f"{supplier_config.get('name', 'supplier')}: запрос {request_id!r} "
            "не определяет response_kind."
        )
    return _normalize_response_kind(
        configured_kind,
        error_type=SupplierRequestError,
    )


def resolve_request_id(
    supplier_config: Mapping[str, Any],
    response_kind: str,
    *,
    request_id: str | None = None,
) -> str:
    """Resolve exactly one request ID for a semantic response kind.

    Args:
        supplier_config: Config containing request rules.
        response_kind: Supported semantic kind to match.
        request_id: Explicit ID to validate instead of searching.

    Returns:
        The explicit ID when it has the requested kind, otherwise the sole
        configured ID whose rule declares that kind.

    Raises:
        SupplierRequestError: If the kind/config is invalid, the explicit ID
            has another kind, or automatic resolution finds zero or multiple
            matches.

    The function performs no I/O and does not mutate the config.
    """
    expected_kind = _normalize_response_kind(
        response_kind,
        error_type=SupplierRequestError,
    )
    supplier_name = str(supplier_config.get("name", "supplier"))

    if request_id is not None:
        actual_kind = get_response_kind(request_id, supplier_config)
        if actual_kind != expected_kind:
            raise SupplierRequestError(
                f"{supplier_name}: запрос {request_id!r} имеет response_kind "
                f"{actual_kind!r}, ожидался {expected_kind!r}."
            )
        return request_id

    matches = [
        configured_id
        for configured_id in _requests_config(supplier_config)
        if isinstance(configured_id, str)
        and get_response_kind(configured_id, supplier_config) == expected_kind
    ]
    if not matches:
        raise SupplierRequestError(
            f"{supplier_name}: нет запроса с response_kind={expected_kind!r}."
        )
    if len(matches) > 1:
        raise SupplierRequestError(
            f"{supplier_name}: несколько запросов имеют "
            f"response_kind={expected_kind!r}: {', '.join(matches)}. "
            "Укажите request_id явно."
        )
    return matches[0]


@dataclass(frozen=True, slots=True)
class RequestContext:
    """
    Runtime values used to resolve a configured supplier request.

    `variables` normally contains credentials loaded by the application from
    environment variables or another secret store. `warehouse`, `now`, and
    `base_path` are optional runtime overrides used by configured request
    preparation. The value is immutable; the library does not read `.env`
    files or keep credentials in supplier configs.
    """

    variables: Mapping[str, Any]
    warehouse: str | None = None
    now: datetime | None = None
    base_path: str | Path | None = None


class _RequiredRequestRule(TypedDict):
    response_kind: str


class RequestRule(_RequiredRequestRule, total=False):
    """Type-checking shape of one declarative HTTP or file request.

    ``response_kind`` is the only required key. Runtime validation in
    :func:`fetch_response` remains authoritative because configs may be loaded
    dynamically and because required fields depend on ``source`` and
    ``response_format``.
    """

    source: Literal["http", "file"]
    method: str
    url: str | Path
    path: str | Path
    response_format: ResponseFormat | Literal["txt", "bin", "xlsx"]
    params: Any
    data: Any
    json: Any
    headers: Mapping[str, Any]
    base_path: str | Path
    open_options: Mapping[str, Any]
    reader_options: Mapping[str, Any]
    load_options: Mapping[str, Any]
    sheet_name: str | int
    header_row: int
    skip_blank_rows: bool
    required_variables: tuple[str, ...]
    prepare_variables: Callable[[RequestContext], Mapping[str, Any]]
    timeout: float


class MappingRule(TypedDict):
    """Type-checking shape of one parsed-record mapping stage.

    ``source_descriptor`` supplies source-field converters and ``mapping``
    maps target keys to callables receiving ``(record, context)``.
    Runtime validation occurs when
    :func:`parse_and_map_response` selects the rule by ``response_kind``.
    """

    source_descriptor: Any
    mapping: Mapping[Any, MappingFunction]


def _require_request_variables(
    request_config: Mapping[str, Any],
    variables: Mapping[str, Any],
    supplier_name: str,
) -> None:
    missing = [
        name
        for name in request_config.get("required_variables", ())
        if variables.get(name) in (None, "")
    ]
    if missing:
        raise SupplierRequestError(
            f"{supplier_name}: отсутствуют параметры запроса: {', '.join(missing)}."
        )


def _format_request_value(value: Any, variables: Mapping[str, Any]) -> Any:
    if isinstance(value, Path):
        return Path(_format_request_value(str(value), variables))
    if isinstance(value, str):
        try:
            return value.format_map(variables)
        except KeyError as exc:
            raise SupplierRequestError(
                f"Не задан параметр шаблона запроса: {exc.args[0]}."
            ) from exc
    if isinstance(value, dict):
        return {
            key: _format_request_value(item, variables)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_format_request_value(item, variables) for item in value]
    if isinstance(value, tuple):
        return tuple(_format_request_value(item, variables) for item in value)
    return value


def _prepare_request(
    request_config: Mapping[str, Any],
    context: RequestContext,
    supplier_name: str,
) -> dict[str, Any]:
    variables = dict(context.variables)
    _require_request_variables(request_config, variables, supplier_name)

    prepare_variables = request_config.get("prepare_variables")
    if prepare_variables is not None:
        if not callable(prepare_variables):
            raise SupplierRequestError(
                f"{supplier_name}: prepare_variables должен быть callable."
            )
        prepared_variables = prepare_variables(context)
        if not isinstance(prepared_variables, Mapping):
            raise SupplierRequestError(
                f"{supplier_name}: prepare_variables должен вернуть Mapping."
            )
        variables.update(prepared_variables)

    return {
        key: _format_request_value(deepcopy(value), variables)
        for key, value in request_config.items()
        if key not in {"prepare_variables", "required_variables"}
    }


def _get_options(config: Mapping[str, Any], name: str) -> dict[str, Any]:
    value = config.get(name)
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise SupplierRequestError(f"{name} должен быть Mapping.")
    return dict(value)


def _normalize_response_format(value: Any) -> ResponseFormat:
    response_format = str(value).lower()
    response_format = _FORMAT_ALIASES.get(response_format, response_format)
    if response_format not in _RESPONSE_FORMATS:
        raise SupplierRequestError(f"Неизвестный формат ответа: {value!r}.")
    return cast(ResponseFormat, response_format)


def _decode_text(
    text: str,
    response_format: ResponseFormat,
    reader_options: Mapping[str, Any],
) -> Any:
    if response_format == "json":
        try:
            return json.loads(text, **reader_options)
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            raise SupplierRequestError("Данные не являются корректным JSON.") from exc
    if response_format == "xml":
        try:
            return xmltodict.parse(text, **reader_options)
        except Exception as exc:
            raise SupplierRequestError("Данные не являются корректным XML.") from exc
    if response_format == "text":
        return text
    if response_format == "csv_list":
        try:
            return [
                list(row)
                for row in csv.reader(io.StringIO(text, newline=""), **reader_options)
            ]
        except (csv.Error, TypeError, ValueError) as exc:
            raise SupplierRequestError("Данные не являются корректным CSV.") from exc
    if response_format == "csv_dict":
        try:
            return [
                dict(row)
                for row in csv.DictReader(
                    io.StringIO(text, newline=""),
                    **reader_options,
                )
            ]
        except (csv.Error, TypeError, ValueError) as exc:
            raise SupplierRequestError("Данные не являются корректным CSV.") from exc
    raise SupplierRequestError(
        f"Формат {response_format!r} нельзя декодировать из текста."
    )


def _xlsx_rows_to_dicts(
    rows: list[list[Any]],
    *,
    header_row: int,
    skip_blank_rows: bool,
) -> list[dict[str, Any]]:
    if isinstance(header_row, bool) or header_row < 1:
        raise SupplierRequestError("header_row должен быть целым числом от 1.")
    if header_row > len(rows):
        raise SupplierRequestError(
            f"В XLSX нет строки заголовков с номером {header_row}."
        )

    header_values = rows[header_row - 1]
    if not header_values:
        raise SupplierRequestError("Строка заголовков XLSX пуста.")

    headers: list[str] = []
    for index, value in enumerate(header_values, start=1):
        if value is None or str(value).strip() == "":
            raise SupplierRequestError(
                f"Заголовок XLSX в колонке {index} пуст."
            )
        headers.append(str(value))

    duplicates = sorted({
        header
        for header in headers
        if headers.count(header) > 1
    })
    if duplicates:
        raise SupplierRequestError(
            f"Заголовки XLSX повторяются: {', '.join(duplicates)}."
        )

    result: list[dict[str, Any]] = []
    for row in rows[header_row:]:
        if skip_blank_rows and all(value is None for value in row):
            continue
        result.append({
            header: row[index] if index < len(row) else None
            for index, header in enumerate(headers)
        })
    return result


def _decode_xlsx(
    source: Path | io.BytesIO,
    response_format: ResponseFormat,
    config: Mapping[str, Any],
) -> list[Any]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise SupplierRequestError(
            "Для формата XLSX требуется openpyxl. "
            "Установите CatLAV с extra: pip install 'catlav[xlsx]'."
        ) from exc

    load_options = _get_options(config, "load_options")
    load_options.setdefault("data_only", True)
    load_options.setdefault("read_only", True)

    try:
        workbook = load_workbook(source, **load_options)
    except Exception as exc:
        raise SupplierRequestError("Не удалось открыть XLSX.") from exc

    try:
        sheet_name = config.get("sheet_name")
        worksheet: Any
        if sheet_name is None:
            worksheet = workbook.active
            if worksheet is None:
                raise SupplierRequestError("В XLSX нет активного листа.")
        elif isinstance(sheet_name, str):
            if sheet_name not in workbook.sheetnames:
                raise SupplierRequestError(
                    f"В XLSX нет листа {sheet_name!r}. "
                    f"Доступны: {', '.join(workbook.sheetnames)}."
                )
            worksheet = workbook[sheet_name]
        elif isinstance(sheet_name, int) and not isinstance(sheet_name, bool):
            try:
                worksheet = workbook.worksheets[sheet_name]
            except IndexError as exc:
                raise SupplierRequestError(
                    f"В XLSX нет листа с индексом {sheet_name}."
                ) from exc
        else:
            raise SupplierRequestError("sheet_name должен быть str, int или None.")

        rows = [
            list(row)
            for row in worksheet.iter_rows(values_only=True)
        ]
    finally:
        workbook.close()

    skip_blank_rows = config.get("skip_blank_rows", True)
    if not isinstance(skip_blank_rows, bool):
        raise SupplierRequestError("skip_blank_rows должен быть bool.")

    if response_format == "xlsx_list":
        if skip_blank_rows:
            return [
                row
                for row in rows
                if not all(value is None for value in row)
            ]
        return rows

    header_row = config.get("header_row", 1)
    if not isinstance(header_row, int):
        raise SupplierRequestError("header_row должен быть int.")
    return _xlsx_rows_to_dicts(
        rows,
        header_row=header_row,
        skip_blank_rows=skip_blank_rows,
    )


def _decode_response(
    response: HttpResponse,
    response_format: ResponseFormat,
    config: Mapping[str, Any],
) -> Any:
    if response_format == "bytes":
        return response.content
    if response_format in {"xlsx_dict", "xlsx_list"}:
        return _decode_xlsx(io.BytesIO(response.content), response_format, config)
    return _decode_text(
        response.text,
        response_format,
        _get_options(config, "reader_options"),
    )


def _load_http(
    prepared: Mapping[str, Any],
    *,
    supplier_name: str,
    request_id: str,
    timeout: float | None,
    client: HttpClient | None,
) -> Any:
    method = str(prepared.get("method", "GET")).upper()
    url = prepared.get("url")
    if not isinstance(url, str) or not url:
        raise SupplierRequestError(
            f"{supplier_name}: не задан URL запроса {request_id!r}."
        )

    response_format = _normalize_response_format(
        prepared.get("response_format", "json")
    )
    effective_timeout = (
        timeout if timeout is not None else prepared.get("timeout", 120)
    )
    kwargs = {
        key: prepared[key]
        for key in ("params", "data", "json", "headers")
        if prepared.get(key) is not None
    }
    kwargs["timeout"] = effective_timeout

    request_client = client
    if request_client is None:
        try:
            import requests
        except ImportError as exc:
            raise SupplierRequestError(
                "Для HTTP-запросов требуется пакет requests."
            ) from exc
        request_client = cast(HttpClient, requests)

    try:
        response = request_client.request(method, url, **kwargs)
        response.raise_for_status()
    except Exception as exc:
        raise SupplierRequestError(
            f"{supplier_name}: HTTP-запрос {request_id!r} "
            f"завершился ошибкой: {exc}"
        ) from exc

    decoded = _decode_response(response, response_format, prepared)
    record_decoded = getattr(request_client, "record_decoded", None)
    if callable(record_decoded):
        try:
            record_decoded(
                decoded,
                response_format=response_format,
                supplier_name=supplier_name,
                request_id=request_id,
            )
        except Exception as exc:
            raise SupplierRequestError(
                f"{supplier_name}: не удалось сохранить декодированный "
                f"ответ запроса {request_id!r}: {exc}"
            ) from exc
    return decoded


def _resolve_file_path(
    prepared: Mapping[str, Any],
    runtime_base_path: str | Path | None,
) -> Path:
    path_value = prepared.get("path")
    if path_value is None:
        path_value = prepared.get("url")
    if not isinstance(path_value, (str, Path)) or not str(path_value):
        raise SupplierRequestError(
            "Для source='file' требуется непустой path (или совместимый url)."
        )

    path = Path(path_value).expanduser()
    if not path.is_absolute():
        base_path = runtime_base_path
        if base_path is None:
            base_path = prepared.get("base_path")
        path = Path(base_path).expanduser() / path if base_path else Path.cwd() / path
    return path.resolve()


def _read_file_text(path: Path, config: Mapping[str, Any]) -> str:
    open_options = _get_options(config, "open_options")
    open_options.setdefault("encoding", "utf-8")
    try:
        with path.open("r", **open_options) as file:
            return file.read()
    except (OSError, TypeError, ValueError) as exc:
        raise SupplierRequestError(f"Не удалось прочитать текстовый файл {path}: {exc}") from exc


def _read_file_bytes(path: Path, config: Mapping[str, Any]) -> bytes:
    open_options = _get_options(config, "open_options")
    try:
        with path.open("rb", **open_options) as file:
            return file.read()
    except (OSError, TypeError, ValueError) as exc:
        raise SupplierRequestError(f"Не удалось прочитать бинарный файл {path}: {exc}") from exc


def _load_file(
    prepared: Mapping[str, Any],
    *,
    supplier_name: str,
    request_id: str,
    base_path: str | Path | None,
) -> Any:
    path = _resolve_file_path(prepared, base_path)
    response_format = _normalize_response_format(
        prepared.get("response_format", "json")
    )

    try:
        if response_format == "bytes":
            return _read_file_bytes(path, prepared)
        if response_format in {"xlsx_dict", "xlsx_list"}:
            return _decode_xlsx(path, response_format, prepared)
        text = _read_file_text(path, prepared)
        return _decode_text(
            text,
            response_format,
            _get_options(prepared, "reader_options"),
        )
    except SupplierRequestError as exc:
        raise SupplierRequestError(
            f"{supplier_name}: файл запроса {request_id!r}: {exc}"
        ) from exc


def fetch_response(
    request_id: str,
    supplier_config: Mapping[str, Any],
    *,
    variables: Mapping[str, Any] | None = None,
    warehouse: str | None = None,
    now: datetime | None = None,
    base_path: str | Path | None = None,
    timeout: float | None = None,
    client: HttpClient | None = None,
) -> Any:
    """
    Fetch and decode one supplier response using request rules from its config.

    Args:
        request_id: Application-defined key in ``supplier_config["requests"]``.
        supplier_config: Supplier config containing a top-level `requests` mapping.
        variables: Runtime template values, usually credentials from a secret store.
        warehouse: Optional warehouse identifier used by dynamic request builders.
        now: Optional timestamp override, useful for deterministic tests.
        base_path: Optional base directory for relative file paths.
        timeout: Optional HTTP timeout override in seconds.
        client: Optional requests-compatible HTTP client used for testing or pooling.

    Returns:
        Decoded Python data according to the configured source and response format.

    Raises:
        SupplierRequestError: If request configuration, credentials, transport,
        HTTP status, or response decoding fails.

    Side effects:
        Performs one synchronous HTTP request or one file read. A client that
        implements ``record_decoded`` may also write diagnostic artifacts.
        The supplier config and runtime variables are not mutated.
    """
    supplier_name = str(supplier_config.get("name", "supplier"))
    request_config = _request_config(request_id, supplier_config)
    get_response_kind(request_id, supplier_config)

    prepared = _prepare_request(
        request_config,
        RequestContext(
            variables=variables or {},
            warehouse=warehouse,
            now=now,
            base_path=base_path,
        ),
        supplier_name,
    )

    source = str(prepared.get("source", "http")).lower()
    if source == "http":
        return _load_http(
            prepared,
            supplier_name=supplier_name,
            request_id=request_id,
            timeout=timeout,
            client=client,
        )
    if source == "file":
        return _load_file(
            prepared,
            supplier_name=supplier_name,
            request_id=request_id,
            base_path=base_path,
        )
    raise SupplierRequestError(
        f"{supplier_name}: неизвестный источник {source!r}."
    )


def fetch_and_parse_response(
    request_id: str,
    supplier_config: dict[str, Any],
    **fetch_kwargs: Any,
) -> list[Any]:
    """
    Fetch a request and parse it according to its declared ``response_kind``.

    ``fetch_kwargs`` are forwarded to :func:`fetch_response`. The function
    returns the configured parser's normalized records and performs the same
    I/O as ``fetch_response``.

    Raises:
        SupplierRequestError: If request selection, loading, or decoding fails.
        SupplierParseError: If the decoded response reports a supplier error
            or no valid parser exists for the declared kind.
    """
    response_kind = get_response_kind(request_id, supplier_config)
    data = fetch_response(request_id, supplier_config, **fetch_kwargs)
    return parse_response(data, response_kind, supplier_config)


def fetch_and_map_response(
    request_id: str,
    supplier_config: dict[str, Any],
    *,
    context: Mapping[str, Any] | None = None,
    **fetch_kwargs: Any,
) -> list[dict[str, Any]]:
    """
    Fetch, parse, and map one response using stages configured for its kind.

    The request rule selects `response_kind`; the matching entries in
    ``parsers`` and ``mappings`` select the processing stages. Keyword
    arguments other than ``context`` are forwarded to :func:`fetch_response`.
    ``context`` supplies already loaded resources to two-argument field mappings;
    it is never sent to the HTTP client.

    Returns:
        Newly allocated target dictionaries with string keys.

    Raises:
        SupplierRequestError: If request selection, loading, or decoding fails.
        SupplierParseError: If parser/mapping configuration or decoded data is
            incompatible with the declared response kind.
        Exception: Conversion and mapping callables may propagate their own
            exceptions unchanged.

    The function performs the same I/O as :func:`fetch_response`; it does not
    mutate decoded supplier records.
    """
    response_kind = get_response_kind(request_id, supplier_config)
    data = fetch_response(request_id, supplier_config, **fetch_kwargs)
    # Справочники нужны обработке товаров; credentials и параметры HTTP
    # по-прежнему проходят отдельно через fetch_kwargs / variables.
    return parse_and_map_response(data, response_kind, supplier_config, context=context)


def _first_match(data: Any, path: str, default: Any = None) -> Any:
    matches = jsonpath.findall(path, data)
    if not matches:
        return default
    return matches[0]


def _raise_supplier_error(config: dict[str, Any], message: Any, code: Any = None) -> None:
    details = f'Ответ: "{message}"'
    if code is not None:
        details += f"\n  Код ответа: {code}"
    raise SupplierParseError(f"{config['name']}: {details}")


def _ensure_success_response(data: Any, config: dict[str, Any]) -> None:
    error_schema = config.get("error")
    if not error_schema:
        return

    if "message_list_path" in error_schema:
        messages = jsonpath.findall(error_schema["message_list_path"], data)
        if messages and all(isinstance(message, str) for message in messages):
            _raise_supplier_error(config, "; ".join(str(message) for message in messages))

    if "flag_path" in error_schema:
        flag = _first_match(data, error_schema["flag_path"])
        if flag == error_schema["error_value"]:
            message = _first_match(data, error_schema["message_path"], "Unknown error")
            code = _first_match(data, error_schema["code_path"])
            _raise_supplier_error(config, message, code)

    if "status_path" in error_schema:
        status = _first_match(data, error_schema["status_path"])
        if status is not None and status != error_schema["ok_value"]:
            message = _first_match(data, error_schema["message_path"], "Unknown error")
            _raise_supplier_error(config, message, status)


def validate_response(data: Any, supplier_config: dict[str, Any]) -> None:
    """Validate only the configured supplier-level success/error contract.

    Args:
        data: Already decoded response.
        supplier_config: Config whose optional top-level ``error`` rule is used.

    Raises:
        SupplierParseError: If configured paths indicate a supplier error.

    Returns ``None`` for success. It performs no parsing, mapping, I/O, or
    mutation and is useful for transport-only response kinds.
    """
    _ensure_success_response(data, supplier_config)


def _require_dict(value: Any, config: dict[str, Any], entity_name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise SupplierParseError(
            f"{config['name']}: ожидался словарь {entity_name}. Получен: {type(value)}"
        )
    return value


def _append_items(result: list[dict[str, Any]], value: Any, config: dict[str, Any]) -> None:
    if isinstance(value, dict):
        result.append(value)
        return

    if isinstance(value, list):
        for item in value:
            result.append(_require_dict(item, config, "товара"))
        return

    raise SupplierParseError(
        f"{config['name']}: ожидался словарь товара или список товаров. Получен: {type(value)}"
    )


def _parse_items(data: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for match in jsonpath.findall(schema["path"], data):
        _append_items(items, match, config)

    if not items:
        raise SupplierParseError(f"{config['name']}: ответ сервера не похож на список товаров.")

    return items


def _transform_split_field(item: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[Any]:
    item = _require_dict(item, config, "категории")
    category_id = item[schema["id_field"]]
    name = item[schema["name_field"]]
    if schema.get("strip_name") and isinstance(name, str):
        name = name.strip()

    return str(category_id).split(schema["separator"]) + [name]


def _transform_fields(item: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[Any]:
    item = _require_dict(item, config, "категории")
    return [item[field] for field in schema["fields"]]


def _transform_two_level_dict(root: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[list[Any]]:
    root = _require_dict(root, config, "корневых категорий")
    rows: list[list[Any]] = []

    for parent_id, parent in root.items():
        parent = _require_dict(parent, config, "категории")
        rows.append([parent_id, parent[schema["name_field"]]])

        children = parent.get(schema["children_field"], {})
        if children is None:
            children = {}
        if not isinstance(children, dict):
            raise SupplierParseError(
                f"{config['name']}: ожидался словарь дочерних категорий. Получен: {type(children)}"
            )

        for child_id, child in children.items():
            child = _require_dict(child, config, "дочерней категории")
            rows.append([parent_id, child_id, child[schema["name_field"]]])

    return rows


def _parse_groups(data: Any, schema: dict[str, Any], config: dict[str, Any]) -> list[list[Any]]:
    matches = jsonpath.findall(schema["path"], data)
    if not matches:
        raise SupplierParseError(f"{config['name']}: ответ сервера не похож на список категорий.")

    transform = schema["transform"]
    kind = transform["kind"]

    if kind == "split_field":
        rows = [_transform_split_field(match, transform, config) for match in matches]
    elif kind == "fields":
        rows = [_transform_fields(match, transform, config) for match in matches]
    elif kind == "two_level_dict":
        if len(matches) != 1:
            raise SupplierParseError(f"{config['name']}: ожидался один корневой словарь категорий.")
        rows = _transform_two_level_dict(matches[0], transform, config)
    else:
        raise SupplierParseError(f"{config['name']}: неизвестный тип преобразования {kind!r}.")

    rows.extend(schema.get("extra_rows", []))
    if schema.get("sort_by_code"):
        rows.sort(key=lambda row: ".".join(str(part) for part in row[:-1]))

    return rows


def _parser_schema(
    response_kind: str,
    supplier_config: Mapping[str, Any],
) -> dict[str, Any]:
    supplier_name = str(supplier_config.get("name", "supplier"))
    parsers = supplier_config.get("parsers")
    if not isinstance(parsers, Mapping):
        raise SupplierParseError(
            f"{supplier_name}: parsers должен быть Mapping."
        )
    schema = parsers.get(response_kind)

    if schema is None:
        raise SupplierParseError(
            f"{supplier_name}: parser для response_kind="
            f"{response_kind!r} не настроен."
        )
    if not isinstance(schema, Mapping):
        raise SupplierParseError(
            f"{supplier_name}: parser для response_kind="
            f"{response_kind!r} должен быть Mapping."
        )
    return dict(schema)


def parse_response(
    data: Any,
    response_kind: str,
    supplier_config: dict[str, Any],
) -> list[Any]:
    """
    Parse an already loaded supplier response into a normalized intermediate view.

    Args:
        data: Server response already loaded as Python data.
        response_kind: Semantic key used to select
            ``supplier_config["parsers"][response_kind]``.
        supplier_config: Supplier config with error schema and parser schemas.

    Returns:
        Records produced by the configured parser implementation. The current
        ``items`` parser returns supplier dictionaries; ``groups`` returns
        category/group rows. The semantic response kind itself does not choose
        the implementation.

    Raises:
        SupplierParseError: If the supplier response is an error, the response
        kind is not parsable, or the response shape does not match the config.

    The function performs no I/O and does not mutate ``data``.
    """
    _ensure_success_response(data, supplier_config)
    normalized_kind = _normalize_response_kind(
        response_kind,
        error_type=SupplierParseError,
    )

    schema = _parser_schema(normalized_kind, supplier_config)
    kind = schema["kind"]
    if kind == "items":
        return _parse_items(data, schema, supplier_config)
    if kind == "groups":
        return _parse_groups(data, schema, supplier_config)

    raise SupplierParseError(f"{supplier_config['name']}: неизвестная схема {kind!r}.")


def _key_to_str(key: Any) -> str:
    if isinstance(key, StrEnum):
        return key.value
    return str(key)


def _stringify_keys(dic: Mapping[Any, Any]) -> dict[str, Any]:
    return {_key_to_str(key): value for key, value in dic.items()}


def map_records(
    records: list[dict[str, Any]],
    source_descriptor: Any,
    mapping: Mapping[Any, MappingFunction],
    *,
    context: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """
    Convert parsed record dictionaries using a descriptor and field mapping.

    Args:
        records: Parsed supplier records.
        source_descriptor: ProductDescriptor-like object that provides source
            field type conversion functions through `dict_view()`.
        mapping: Target keys mapped to callables receiving ``(record, context)``.
            The record has already passed source-field conversion.
        context: Application resources, already loaded and normalized. Names are
            copied into a read-only MappingContext for this call. Resource objects
            are shared and must be treated as read-only. Omission creates a fresh
            empty context. No resources are loaded here.

    Returns:
        New mapped dictionaries with plain string keys. Input records are
        copied before type conversion.

    Raises:
        TypeError: If context is not a mapping, or records/configured converters
            do not satisfy the conversion helper contract.
        Exception: Source converters and target mapping callables propagate
            their own exceptions unchanged.

    The input dictionaries are not mutated. Only their shallow copies are
    type-converted before mapping.
    """
    # Один контекст обслуживает все поля и товары этой обработки. Новый вызов
    # получает новый контейнер, поэтому состав справочников не «протекает» между загрузками.
    mapping_context = MappingContext(context)
    typed_records = [record.copy() for record in records]
    type_map = source_descriptor.dict_view(key="key", value="fun")
    apply_cvt_dict_to_dicts(typed_records, type_map)

    return [
        _stringify_keys(map_dic_to_dic(record, mapping, context=mapping_context))
        for record in typed_records
    ]


def _mapping_rule(
    response_kind: str,
    supplier_config: Mapping[str, Any],
) -> MappingRule:
    supplier_name = str(supplier_config.get("name", "supplier"))
    mappings = supplier_config.get("mappings")
    if not isinstance(mappings, Mapping):
        raise SupplierParseError(
            f"{supplier_name}: mappings должен быть Mapping."
        )

    rule = mappings.get(response_kind)
    if rule is None:
        raise SupplierParseError(
            f"{supplier_name}: mapping для response_kind="
            f"{response_kind!r} не настроен."
        )
    if not isinstance(rule, Mapping):
        raise SupplierParseError(
            f"{supplier_name}: mapping для response_kind="
            f"{response_kind!r} должен быть Mapping."
        )

    source_descriptor = rule.get("source_descriptor")
    mapping = rule.get("mapping")
    if source_descriptor is None:
        raise SupplierParseError(
            f"{supplier_name}: mapping для response_kind={response_kind!r} "
            "не определяет source_descriptor."
        )
    if not isinstance(mapping, Mapping):
        raise SupplierParseError(
            f"{supplier_name}: mapping для response_kind={response_kind!r} "
            "не определяет Mapping в поле mapping."
        )
    return {
        "source_descriptor": source_descriptor,
        "mapping": mapping,
    }


def parse_and_map_response(
    data: Any,
    response_kind: str,
    supplier_config: dict[str, Any],
    *,
    context: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Parse decoded data and apply the mapping configured for its kind.

    Args:
        data: Already decoded supplier response.
        response_kind: Semantic key selecting both parser and mapping rules.
        supplier_config: Config containing ``parsers`` and ``mappings``.
        context: Prepared resources for two-argument mappings. Forwarded to
            :func:`map_records`; never loaded or saved by this function.

    Returns:
        Newly allocated target dictionaries with string keys.

    Raises:
        SupplierParseError: If the kind, parser, mapping, supplier response, or
            intermediate record shape is invalid.
        Exception: Converter and mapping callables may propagate their own
            exceptions unchanged.

    The function performs no I/O and does not mutate decoded supplier records.
    """
    normalized_kind = _normalize_response_kind(
        response_kind,
        error_type=SupplierParseError,
    )
    mapping_rule = _mapping_rule(normalized_kind, supplier_config)
    records = parse_response(data, normalized_kind, supplier_config)
    if not all(isinstance(record, dict) for record in records):
        raise SupplierParseError(
            f"{supplier_config['name']}: mapping для response_kind="
            f"{normalized_kind!r} требует словари после parsing."
        )
    return map_records(
        records,
        mapping_rule["source_descriptor"],
        mapping_rule["mapping"],
        context=context,
    )
