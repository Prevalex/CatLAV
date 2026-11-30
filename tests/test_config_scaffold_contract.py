from __future__ import annotations

import ast
import importlib
import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from catlav import SupplierRegistry, fetch_and_map_response
from catlav_scaffold.cli import (
    _run_supplier,
    MappingGuess,
    build_arg_parser,
    infer_fields,
    infer_mapping_guesses,
    load_catalog,
    load_own_fields,
    pair_products,
    parse_join,
    render_init,
    render_mapping,
    render_own,
    render_schema,
    render_transport,
    resolve_vocabulary_module,
    validate_pairing_options,
    validate_vocabulary_member,
    write_supplier_package,
)


REQUEST_IDS_MODULE = "catalog_app.catalog_config.request_ids"
RESPONSE_KINDS_MODULE = "catalog_app.catalog_config.response_kinds"


def write_catalog(path: Path, products: list[dict[str, object]]) -> None:
    path.write_text(
        json.dumps({"origin": "test", "prod_list": products}),
        encoding="utf-8",
    )


def write_own_module(
    root: Path,
    module_root: str,
    members: list[tuple[str, str]],
) -> str:
    package = root / module_root
    catalog_config = package / "catalog_config"
    catalog_config.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    (catalog_config / "__init__.py").write_text("", encoding="utf-8")
    member_lines = "\n".join(
        f"    {name} = {value!r}"
        for name, value in members
    )
    (catalog_config / "schema.py").write_text(
        "from enum import StrEnum\n\n\n"
        "class OwnKey(StrEnum):\n"
        f"{member_lines}\n",
        encoding="utf-8",
    )
    return f"{module_root}.catalog_config.schema"


def test_scaffold_is_exposed_as_a_separate_distributed_cli_package() -> None:
    project_root = Path(__file__).parents[1]
    pyproject = tomllib.loads(
        (project_root / "pyproject.toml").read_text(encoding="utf-8")
    )

    assert pyproject["project"]["scripts"]["catlav-scaffold"] == (
        "catlav_scaffold.cli:main"
    )
    assert "catlav_scaffold" in pyproject["tool"]["setuptools"]["packages"]["find"][
        "include"
    ]

    module_result = subprocess.run(
        [sys.executable, "-m", "catlav_scaffold", "--help"],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )
    wrapper_result = subprocess.run(
        [sys.executable, "tools/config_scaffold.py", "--help"],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )
    runtime_result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import catlav, sys; assert 'catlav_scaffold' not in sys.modules",
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )

    assert module_result.returncode == 0, module_result.stderr
    assert module_result.stdout.startswith("usage: catlav-scaffold")
    assert "{own,supplier}" in module_result.stdout
    assert wrapper_result.returncode == 0, wrapper_result.stderr
    assert "{own,supplier}" in wrapper_result.stdout
    assert runtime_result.returncode == 0, runtime_result.stderr


def test_cli_has_separate_own_and_supplier_modes_without_legacy_output() -> None:
    parser = build_arg_parser()

    own = parser.parse_args(
        [
            "own",
            "--input",
            "own.json",
            "--out",
            "catalog_app/catalog_config/schema.py",
        ]
    )
    supplier = parser.parse_args(
        [
            "supplier",
            "--name",
            "demo",
            "--input",
            "source.json",
            "--own-module",
            "catalog_app.catalog_config.schema",
            "--out",
            "catalog_app/catalog_config/suppliers",
        ]
    )

    assert own.command == "own"
    assert supplier.command == "supplier"
    assert supplier.supplier_name == "demo"
    assert supplier.request_id == "catalog"
    assert supplier.response_kind == "catalog"
    assert supplier.own_input is None
    assert supplier.own_product_list_key is None
    assert supplier.join is None
    assert supplier.request_ids_module is None
    assert supplier.response_kinds_module is None
    assert not hasattr(own, "output")
    assert not hasattr(supplier, "output")

    with pytest.raises(SystemExit):
        parser.parse_args(
            [
                "own",
                "--input",
                "own.json",
                "--output",
                "own.py",
            ]
        )

    with pytest.raises(SystemExit):
        parser.parse_args(
            [
                "supplier",
                "--tag",
                "demo",
                "--input",
                "source.json",
                "--own-module",
                "catalog_app.catalog_config.schema",
                "--out",
                "catalog_app/catalog_config/suppliers",
            ]
        )


def test_vocabulary_modules_are_inferred_next_to_own_schema() -> None:
    own_module = "catalog_app.catalog_config.schema"

    assert resolve_vocabulary_module(
        own_module,
        None,
        "request_ids",
    ) == REQUEST_IDS_MODULE
    assert resolve_vocabulary_module(
        own_module,
        None,
        "response_kinds",
    ) == RESPONSE_KINDS_MODULE
    assert resolve_vocabulary_module(
        own_module,
        "custom.request_vocabulary",
        "request_ids",
    ) == "custom.request_vocabulary"


def test_supplier_cli_generates_enum_backed_config_from_inferred_modules(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source_path = tmp_path / "source.json"
    module_root = "generated_scaffold_app"
    own_module = write_own_module(
        tmp_path,
        module_root,
        [("OwnCode", "OwnCode"), ("OwnName", "OwnName")],
    )
    out_dir = tmp_path / module_root / "catalog_config" / "suppliers"
    write_catalog(source_path, [{"code": "001"}])
    args = build_arg_parser().parse_args(
        [
            "supplier",
            "--name",
            "demo",
            "--input",
            str(source_path),
            "--own-module",
            own_module,
            "--out",
            str(out_dir),
        ]
    )

    monkeypatch.syspath_prepend(str(tmp_path))
    importlib.invalidate_caches()
    try:
        _run_supplier(args)
    finally:
        for name in tuple(sys.modules):
            if name == module_root or name.startswith(f"{module_root}."):
                sys.modules.pop(name, None)

    transport = (out_dir / "demo" / "transport.py").read_text(encoding="utf-8")
    init = (out_dir / "demo" / "__init__.py").read_text(encoding="utf-8")
    mapping = (out_dir / "demo" / "mapping.py").read_text(encoding="utf-8")
    assert f"from {module_root}.catalog_config.request_ids import RequestId" in transport
    assert (
        f"from {module_root}.catalog_config.response_kinds import ResponseKind"
        in transport
    )
    assert "RequestId.catalog" in transport
    assert "ResponseKind.catalog" in transport
    assert (
        f"from {module_root}.catalog_config.response_kinds import ResponseKind"
        in init
    )
    assert "ResponseKind.catalog" in init
    assert "OwnKey.OwnCode" in mapping
    assert "OwnKey.OwnName" in mapping
    assert mapping.count("TODO: mapping requires implementation.") == 2


def test_load_own_fields_uses_own_key_members_as_the_mapping_contract(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module_root = "generated_own_contract_app"
    own_module = write_own_module(
        tmp_path,
        module_root,
        [("PartNum", "PartNum"), ("display_name", "Part Name")],
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    importlib.invalidate_caches()
    try:
        fields = load_own_fields(own_module)
    finally:
        for name in tuple(sys.modules):
            if name == module_root or name.startswith(f"{module_root}."):
                sys.modules.pop(name, None)

    assert [(field.enum_name, field.source_key) for field in fields] == [
        ("PartNum", "PartNum"),
        ("display_name", "Part Name"),
    ]


def test_supplier_cli_uses_paired_catalogs_only_for_explicit_join_inference(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module_root = "generated_paired_scaffold_app"
    own_module = write_own_module(
        tmp_path,
        module_root,
        [
            ("OwnCode", "OwnCode"),
            ("OwnName", "OwnName"),
            ("Calculated", "Calculated"),
        ],
    )
    source_path = tmp_path / "source.json"
    own_path = tmp_path / "own.json"
    out_dir = tmp_path / module_root / "catalog_config" / "suppliers"
    write_catalog(
        source_path,
        [
            {"code": "A", "name": "Alpha"},
            {"code": "B", "name": "Beta"},
        ],
    )
    write_catalog(
        own_path,
        [
            {"OwnCode": "B", "OwnName": "Beta", "Calculated": "B/Beta"},
            {"OwnCode": "A", "OwnName": "Alpha", "Calculated": "A/Alpha"},
        ],
    )
    args = build_arg_parser().parse_args(
        [
            "supplier",
            "--name",
            "demo",
            "--input",
            str(source_path),
            "--own-input",
            str(own_path),
            "--join",
            "code=OwnCode",
            "--own-module",
            own_module,
            "--out",
            str(out_dir),
        ]
    )

    monkeypatch.syspath_prepend(str(tmp_path))
    importlib.invalidate_caches()
    try:
        _run_supplier(args)
    finally:
        for name in tuple(sys.modules):
            if name == module_root or name.startswith(f"{module_root}."):
                sys.modules.pop(name, None)

    mapping = (out_dir / "demo" / "mapping.py").read_text(encoding="utf-8")
    assert "record[SupplierKey.code]" in mapping
    assert "record[SupplierKey.name]" in mapping
    assert "_mapping_required('Calculated')" in mapping


@pytest.mark.parametrize(
    ("own_input", "own_product_list_key", "join", "message"),
    [
        (Path("own.json"), None, None, "--own-input is only used with --join"),
        (None, None, "code=PartNum", "--join requires --own-input"),
        (
            None,
            "items",
            None,
            "--own-product-list-key requires --join and --own-input",
        ),
    ],
)
def test_paired_mapping_options_must_be_used_as_one_mode(
    own_input: Path | None,
    own_product_list_key: str | None,
    join: str | None,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        validate_pairing_options(
            own_input=own_input,
            own_product_list_key=own_product_list_key,
            join=join,
        )


@pytest.mark.parametrize("value", ["daily-price", "DailyPrice", "class", ""])
def test_vocabulary_members_must_be_canonical_python_identifiers(value: str) -> None:
    with pytest.raises(ValueError):
        validate_vocabulary_member(value, "Request ID")


def test_load_catalog_keeps_header_separate_from_products(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    write_catalog(path, [{"code": "001"}])

    sample = load_catalog(path)

    assert sample.header == {"origin": "test"}
    assert sample.products == [{"code": "001"}]
    assert sample.product_list_key == "prod_list"
    assert sample.root_is_list is False


def test_inference_preserves_numeric_looking_identifiers_as_strings() -> None:
    fields = infer_fields(
        [
            {"code": "001", "price": 1.5, "stock": "Y"},
            {"code": "002", "price": 2.0, "stock": "N"},
        ],
        bool_fields={"stock"},
    )

    inferred = {field.source_key: field.type_ref for field in fields}
    assert inferred == {"code": "str", "price": "float", "stock": "bool"}


def test_explicit_type_override_is_still_marked_for_human_review() -> None:
    fields = infer_fields(
        [{"price": "1.25"}],
        type_overrides={"price": "float"},
    )

    assert fields[0].type_ref == "float"
    assert "TODO: inferred type; verify against the data contract." in render_schema(
        "demo",
        fields,
    )


def test_generated_own_schema_marks_every_inferred_type_for_review() -> None:
    fields = infer_fields([{"PartNum": "001", "Price": 2.5}])

    code = render_own(fields)

    ast.parse(code)
    assert "class OwnKey(StrEnum):" in code
    assert "OWN_FIELDS = {" in code
    assert code.count("TODO: inferred type; verify against the data contract.") == 2


def test_join_pairs_reordered_and_filtered_products() -> None:
    source = [
        {"code": "A", "name": "Alpha"},
        {"code": "B", "name": "Beta"},
        {"code": "C", "name": "Filtered"},
    ]
    own = [
        {"OwnCode": "b", "OwnName": "Beta"},
        {"OwnCode": "a", "OwnName": "Alpha"},
    ]

    pairs = pair_products(source, own, parse_join("code=OwnCode"))

    assert [(item[0]["code"], item[1]["OwnCode"]) for item in pairs] == [
        ("B", "b"),
        ("A", "a"),
    ]


def test_join_rejects_an_own_product_without_source_match() -> None:
    with pytest.raises(ValueError, match="1 own product"):
        pair_products(
            [{"code": "A"}],
            [{"OwnCode": "B"}],
            ("code", "OwnCode"),
        )


def test_join_rejects_duplicate_source_identifiers() -> None:
    with pytest.raises(ValueError, match="not unique"):
        pair_products(
            [{"code": "A"}, {"code": "a"}],
            [{"OwnCode": "A"}],
            ("code", "OwnCode"),
        )


def test_mapping_inference_uses_only_one_unambiguous_exact_source_field() -> None:
    source = [
        {"code": "A", "name": "Alpha", "duplicate": "Alpha"},
        {"code": "B", "name": "Beta", "duplicate": "Beta"},
    ]
    own = [
        {"OwnCode": "A", "OwnName": "Alpha", "Calculated": "A/Alpha"},
        {"OwnCode": "B", "OwnName": "Beta", "Calculated": "B/Beta"},
    ]
    source_fields = infer_fields(source)
    own_fields = infer_fields(own)
    pairs = pair_products(source, own, ("code", "OwnCode"))

    guesses = infer_mapping_guesses(pairs, source_fields, own_fields)

    assert guesses == [
        MappingGuess("OwnCode", "code"),
        MappingGuess("OwnName", None),
        MappingGuess("Calculated", None),
    ]


def test_generated_mapping_marks_guesses_and_missing_rules_in_english() -> None:
    source_fields = infer_fields([{"code": "A", "name": "Alpha"}])
    own_fields = infer_fields([{"OwnCode": "A", "Calculated": "A/Alpha"}])
    guesses = [
        MappingGuess("OwnCode", "code"),
        MappingGuess("Calculated", None),
    ]

    code = render_mapping(
        source_fields,
        own_fields,
        guesses,
        "catalog_app.catalog_config.schema",
    )

    ast.parse(code)
    assert "TODO: inferred mapping; verify against the business rules." in code
    assert "TODO: mapping requires implementation." in code
    assert "record[SupplierKey.code]" in code
    assert "lambda record, context:" in code
    assert '_mapping_required(\'Calculated\')' in code


def test_generated_supplier_package_matches_current_minimal_contract(tmp_path: Path) -> None:
    source_fields = infer_fields([{"code": "001", "name": "Product"}])
    own_fields = infer_fields([{"PartNum": "001", "PartName": "Product"}])
    guesses = [
        MappingGuess("PartNum", "code"),
        MappingGuess("PartName", "name"),
    ]

    supplier_dir = write_supplier_package(
        tmp_path,
        "Demo Supplier",
        schema_code=render_schema("Demo Supplier", source_fields),
        mapping_code=render_mapping(
            source_fields,
            own_fields,
            guesses,
            "catalog_app.catalog_config.schema",
        ),
        transport_code=render_transport(
            "Demo Supplier",
            request_ids_module=REQUEST_IDS_MODULE,
            response_kinds_module=RESPONSE_KINDS_MODULE,
        ),
        init_code=render_init(
            "Demo Supplier",
            response_kinds_module=RESPONSE_KINDS_MODULE,
        ),
    )

    assert sorted(path.name for path in supplier_dir.iterdir()) == [
        "__init__.py",
        "mapping.py",
        "schema.py",
        "transport.py",
    ]
    for path in supplier_dir.iterdir():
        ast.parse(path.read_text(encoding="utf-8"))

    transport = (supplier_dir / "transport.py").read_text(encoding="utf-8")
    init = (supplier_dir / "__init__.py").read_text(encoding="utf-8")
    assert '"source": "file"' in transport
    assert "'{demo_supplier_catalog_file}'" not in transport
    assert '"{demo_supplier_catalog_file}"' in transport
    assert f"from {REQUEST_IDS_MODULE} import RequestId" in transport
    assert f"from {RESPONSE_KINDS_MODULE} import ResponseKind" in transport
    assert "REQUESTS: dict[RequestId, RequestRule]" in transport
    assert "RequestId.catalog" in transport
    assert '"response_kind": ResponseKind.catalog' in transport
    assert f"from {RESPONSE_KINDS_MODULE} import ResponseKind" in init
    assert "ResponseKind.catalog" in init
    assert '"kind": "items"' in init
    assert '"mapping": supplier_to_own' in init
    assert "groups" not in init
    assert "application." not in transport


def test_rendered_supplier_types_are_always_marked_for_review() -> None:
    fields = infer_fields([{"code": "001", "price": 2.5}])

    schema = render_schema("demo", fields)

    assert schema.count("TODO: inferred type; verify against the data contract.") == 2


def test_supplier_generation_preflights_all_files_before_writing(tmp_path: Path) -> None:
    supplier_dir = tmp_path / "demo"
    supplier_dir.mkdir()
    existing_schema = supplier_dir / "schema.py"
    existing_schema.write_text("user content\n", encoding="utf-8")

    with pytest.raises(FileExistsError):
        write_supplier_package(
            tmp_path,
            "demo",
            schema_code="generated schema\n",
            mapping_code="generated mapping\n",
            transport_code="generated transport\n",
            init_code="generated init\n",
        )

    assert existing_schema.read_text(encoding="utf-8") == "user content\n"
    assert not (supplier_dir / "__init__.py").exists()


def test_generated_files_run_as_an_offline_catalog_pipeline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app = tmp_path / "generated_catalog_app"
    catalog_config = app / "catalog_config"
    suppliers = catalog_config / "suppliers"
    suppliers.mkdir(parents=True)
    (app / "__init__.py").write_text("", encoding="utf-8")
    (catalog_config / "__init__.py").write_text("", encoding="utf-8")
    (suppliers / "__init__.py").write_text("", encoding="utf-8")
    (catalog_config / "request_ids.py").write_text(
        "from enum import StrEnum\n\n"
        "class RequestId(StrEnum):\n"
        '    catalog = "catalog"\n',
        encoding="utf-8",
    )
    (catalog_config / "response_kinds.py").write_text(
        "from enum import StrEnum\n\n"
        "class ResponseKind(StrEnum):\n"
        '    catalog = "catalog"\n',
        encoding="utf-8",
    )

    source_path = tmp_path / "source.json"
    source_products: list[dict[str, object]] = [
        {"code": "001", "name": "Alpha"},
        {"code": "002", "name": "Beta"},
    ]
    own_products: list[dict[str, object]] = [
        {"OwnCode": "002", "OwnName": "Beta"},
        {"OwnCode": "001", "OwnName": "Alpha"},
    ]
    write_catalog(source_path, source_products)
    source_fields = infer_fields(source_products)
    own_fields = infer_fields(own_products)
    pairs = pair_products(source_products, own_products, ("code", "OwnCode"))
    guesses = infer_mapping_guesses(pairs, source_fields, own_fields)

    (catalog_config / "schema.py").write_text(
        render_own(own_fields),
        encoding="utf-8",
    )
    write_supplier_package(
        suppliers,
        "demo",
        schema_code=render_schema("demo", source_fields),
        mapping_code=render_mapping(
            source_fields,
            own_fields,
            guesses,
            "generated_catalog_app.catalog_config.schema",
        ),
        transport_code=render_transport(
            "demo",
            request_ids_module=(
                "generated_catalog_app.catalog_config.request_ids"
            ),
            response_kinds_module=(
                "generated_catalog_app.catalog_config.response_kinds"
            ),
        ),
        init_code=render_init(
            "demo",
            response_kinds_module=(
                "generated_catalog_app.catalog_config.response_kinds"
            ),
        ),
    )

    monkeypatch.syspath_prepend(str(tmp_path))
    importlib.invalidate_caches()
    try:
        module = importlib.import_module(
            "generated_catalog_app.catalog_config.suppliers.demo"
        )
        request_ids = importlib.import_module(
            "generated_catalog_app.catalog_config.request_ids"
        )
        config = module.supplier_config
        SupplierRegistry(response_kinds=("catalog",)).register(config)

        products = fetch_and_map_response(
            request_ids.RequestId.catalog,
            config,
            variables={"demo_catalog_file": source_path},
        )
    finally:
        for name in tuple(sys.modules):
            if name == "generated_catalog_app" or name.startswith(
                "generated_catalog_app."
            ):
                sys.modules.pop(name, None)

    assert products == [
        {"OwnCode": "001", "OwnName": "Alpha"},
        {"OwnCode": "002", "OwnName": "Beta"},
    ]
