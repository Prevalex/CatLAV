from catlav_recat_config.deps_mapping_example import map_reference_fields


def test_bundled_config_example_uses_the_current_two_argument_mapping_contract() -> None:
    products = map_reference_fields()

    assert len(products) == 10
    assert products[0]["Vendor"] == "Kingsignal"
    assert products[0]["GroupID"] == ["1513", "24"]
