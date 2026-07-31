"""Live smoke test for every web request configured by the application.

Unlike ``application.smoke_test``, this module uses real supplier endpoints.
It intentionally runs requests sequentially because supplier APIs may be slow
or rate-limited.
"""

from __future__ import annotations

import argparse
import os
import time
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any
from urllib.parse import quote, quote_plus

from application.catalog_config.response_kinds import ResponseKind
from application.runtime import catlav
from catlav import (
    get_response_kind,
    parse_and_map_response,
    parse_response,
    validate_response,
)


APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
DEFAULT_ENV_CANDIDATES = (
    APP_DIR / ".env",
    PROJECT_DIR / ".env",
    Path.cwd() / ".env",
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Call real supplier endpoints and validate every configured response. "
            "Requests run sequentially."
        ),
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        help=(
            "Credentials file. If omitted, the script checks application/.env, "
            "the project .env, and ./.env."
        ),
    )
    parser.add_argument(
        "--only",
        action="append",
        metavar="SUPPLIER.REQUEST",
        help=(
            "Run only this case, for example --only erc.catalog. "
            "May be supplied more than once."
        ),
    )
    parser.add_argument(
        "--timeout",
        type=float,
        help="Override every configured request timeout, in seconds.",
    )
    parser.add_argument(
        "--mti-warehouse",
        help="Override mti_warehouse for the MTI catalog request.",
    )
    parser.add_argument(
        "--system-trust",
        action="store_true",
        help=(
            "Use the operating-system certificate store through truststore. "
            "Useful with corporate proxies or HTTPS-inspecting antivirus software."
        ),
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop after the first failed or skipped request.",
    )
    return parser


def configured_cases() -> list[tuple[str, str]]:
    cases: list[tuple[str, str]] = []
    for supplier_name, config in catlav.suppliers.items():
        requests_config = config.get("requests", {})
        if not isinstance(requests_config, Mapping):
            continue
        for request_id in requests_config:
            get_response_kind(request_id, config)
            cases.append((supplier_name, request_id))
    return cases


def select_cases(requested: list[str] | None) -> list[tuple[str, str]]:
    available = configured_cases()
    if not requested:
        return available

    available_names = {
        f"{supplier}.{request_id}": (supplier, request_id)
        for supplier, request_id in available
    }
    unknown = sorted(set(requested) - set(available_names))
    if unknown:
        choices = ", ".join(available_names)
        raise ValueError(
            f"Unknown --only value(s): {', '.join(unknown)}. Available: {choices}."
        )
    return [available_names[name] for name in requested]


def find_env_file(explicit_path: Path | None) -> Path | None:
    if explicit_path is not None:
        path = explicit_path.expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Credentials file not found: {path}")
        return path

    configured_path = os.environ.get("CATLAV_ENV_FILE")
    if configured_path:
        path = Path(configured_path).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"CATLAV_ENV_FILE not found: {path}")
        return path

    seen: set[Path] = set()
    for candidate in DEFAULT_ENV_CANDIDATES:
        path = candidate.expanduser().resolve()
        if path not in seen and path.is_file():
            return path
        seen.add(path)
    return None


def load_env_file(path: Path | None) -> dict[str, str]:
    if path is None:
        return {}
    try:
        from dotenv import dotenv_values
    except ImportError as exc:
        raise RuntimeError(
            "Reading .env requires python-dotenv. Install application dependencies "
            "with: python -m pip install -r application/requirements.txt"
        ) from exc

    values = dotenv_values(path)
    return {
        str(key): str(value)
        for key, value in values.items()
        if value is not None
    }


def required_variable_names(
    cases: Iterable[tuple[str, str]],
) -> set[str]:
    names: set[str] = set()
    for supplier_name, request_id in cases:
        config = catlav.config(supplier_name)
        request_config = config["requests"][request_id]
        names.update(request_config.get("required_variables", ()))
    names.add("mti_warehouse")
    return names


def load_variables(
    env_file: Path | None,
    cases: list[tuple[str, str]],
) -> dict[str, str]:
    file_values = load_env_file(env_file)
    variables: dict[str, str] = {}
    for name in required_variable_names(cases):
        value = os.environ.get(name, file_values.get(name))
        if value not in (None, ""):
            variables[name] = str(value)
    return variables


def missing_variables(
    supplier_name: str,
    request_id: str,
    variables: Mapping[str, str],
) -> list[str]:
    request_config = catlav.config(supplier_name)["requests"][request_id]
    return [
        name
        for name in request_config.get("required_variables", ())
        if variables.get(name) in (None, "")
    ]


def secret_variants(variables: Mapping[str, str]) -> list[str]:
    secrets: set[str] = set()
    for name, value in variables.items():
        if name == "mti_warehouse" or not value:
            continue
        secrets.update((value, quote(value, safe=""), quote_plus(value, safe="")))
    return sorted(secrets, key=len, reverse=True)


def redact(value: object, secrets: Iterable[str]) -> str:
    text = str(value)
    for secret in secrets:
        if secret:
            text = text.replace(secret, "***")
    return text


def payload_summary(data: Any) -> str:
    if isinstance(data, dict):
        return f"dict with {len(data)} top-level key(s)"
    if isinstance(data, list):
        return f"list with {len(data)} item(s)"
    if isinstance(data, bytes):
        return f"bytes with {len(data)} byte(s)"
    if isinstance(data, str):
        return f"text with {len(data)} character(s)"
    return type(data).__name__


def require_non_empty(data: Any) -> None:
    if data is None or data == "" or data == b"":
        raise ValueError("Supplier returned an empty response.")
    if isinstance(data, (dict, list)) and not data:
        raise ValueError("Supplier returned an empty collection.")


def validate_case(
    supplier_name: str,
    request_id: str,
    data: Any,
) -> str:
    config = catlav.config(supplier_name)
    validate_response(data, config)  # type: ignore[arg-type]
    require_non_empty(data)
    response_kind = get_response_kind(request_id, config)
    mappings = config.get("mappings", {})
    parsers = config.get("parsers", {})

    if isinstance(mappings, Mapping) and response_kind in mappings:
        mapped = parse_and_map_response(
            data,
            response_kind,
            config,  # type: ignore[arg-type]
        )
        if not mapped:
            raise ValueError("Mapped response is empty.")
        return f"{payload_summary(data)}; {len(mapped)} mapped record(s)"

    if isinstance(parsers, Mapping) and response_kind in parsers:
        parsed = parse_response(
            data,
            response_kind,
            config,  # type: ignore[arg-type]
        )
        if not parsed:
            raise ValueError("Parsed response is empty.")
        return f"{payload_summary(data)}; {len(parsed)} parsed record(s)"

    return payload_summary(data)


def enable_system_trust() -> None:
    try:
        import truststore
    except ImportError as exc:
        raise RuntimeError(
            "--system-trust requires truststore. Install application dependencies "
            "with: python -m pip install -r application/requirements.txt"
        ) from exc
    truststore.inject_into_ssl()


def run_case(
    supplier_name: str,
    request_id: str,
    *,
    variables: Mapping[str, str],
    timeout: float | None,
    mti_warehouse: str | None,
    client: Any,
) -> str:
    kwargs: dict[str, Any] = {
        "variables": variables,
        "client": client,
    }
    if timeout is not None:
        kwargs["timeout"] = timeout
    if (
        supplier_name == "mti"
        and (
            get_response_kind(request_id, catlav.config(supplier_name))
            == ResponseKind.catalog
        )
        and mti_warehouse
    ):
        kwargs["warehouse"] = mti_warehouse

    data = catlav.fetch(supplier_name, request_id, **kwargs)
    return validate_case(supplier_name, request_id, data)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.timeout is not None and args.timeout <= 0:
        parser.error("--timeout must be greater than zero")

    try:
        cases = select_cases(args.only)
        env_file = find_env_file(args.env_file)
        variables = load_variables(env_file, cases)
        if args.mti_warehouse:
            variables["mti_warehouse"] = args.mti_warehouse
        if args.system_trust:
            enable_system_trust()
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))

    from requests import Session

    print(f"Credentials: {env_file if env_file else 'process environment only'}")
    print(f"Cases: {', '.join(f'{supplier}.{request}' for supplier, request in cases)}")
    print("Requests are executed sequentially.\n")

    failures = 0
    skipped = 0
    secrets = secret_variants(variables)

    with Session() as session:
        for supplier_name, request_id in cases:
            case_name = f"{supplier_name}.{request_id}"
            missing = missing_variables(supplier_name, request_id, variables)
            if missing:
                skipped += 1
                print(f"{case_name}: SKIP — missing {', '.join(missing)}", flush=True)
                if args.fail_fast:
                    break
                continue

            configured_timeout = catlav.config(supplier_name)["requests"][
                request_id
            ].get("timeout", 120)
            effective_timeout = args.timeout or configured_timeout
            print(
                f"{case_name}: START (timeout={effective_timeout}s)",
                flush=True,
            )
            started = time.monotonic()
            try:
                details = run_case(
                    supplier_name,
                    request_id,
                    variables=variables,
                    timeout=args.timeout,
                    mti_warehouse=args.mti_warehouse,
                    client=session,
                )
            except KeyboardInterrupt:
                print(f"\n{case_name}: INTERRUPTED", flush=True)
                return 130
            except Exception as exc:
                failures += 1
                elapsed = time.monotonic() - started
                print(
                    f"{case_name}: FAIL ({elapsed:.1f}s) — "
                    f"{redact(exc, secrets)}",
                    flush=True,
                )
                if args.fail_fast:
                    break
            else:
                elapsed = time.monotonic() - started
                print(
                    f"{case_name}: OK ({elapsed:.1f}s) — {details}",
                    flush=True,
                )

    print(
        f"\nFinished: {len(cases) - failures - skipped} OK, "
        f"{failures} failed, {skipped} skipped."
    )
    return 1 if failures or skipped else 0


if __name__ == "__main__":
    raise SystemExit(main())
