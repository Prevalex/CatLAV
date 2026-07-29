from tools.codegen import render_init, render_transport


def test_generated_supplier_uses_response_kinds_and_parsers() -> None:
    transport = render_transport()
    init = render_init("demo")

    assert "from application.response_kinds import ResponseKind" in transport
    assert '"response_kind": ResponseKind.catalog' in transport
    assert '"catalog": {' in transport
    assert '"parsers": {' in init
    assert '"mappings": {' in init
    assert '"mapping": supplier_to_own' in init
    assert "ResponseKind.catalog: {" in init
    assert "ResponseKind.groups: {" in init
    assert '"source_descriptor": supplier_descriptor' in init
    assert '"to_own": supplier_to_own' not in init
    assert '"cat": {' not in init
    assert '"grp": {' not in init
