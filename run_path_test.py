from __future__ import annotations

from pathlib import Path

from alib import read_pydata_from_json_file, save_pydata_to_json_file
from supplier import parse_catalog_to_own
from supplier_config import erc_config


DEFAULT_ERC_RESPONSE = Path(r"D:\aLX\CodeWorks\Pycharm\Wrk\PyCat\.PyCat.Tmp\$ERC_CAT.json")
DEFAULT_ERC_OUTPUT = Path("ERC_DST.json")


def run_erc_path(
    response_path: Path = DEFAULT_ERC_RESPONSE,
    output_path: Path = DEFAULT_ERC_OUTPUT,
) -> list[dict]:
    data = read_pydata_from_json_file(response_path)
    own_products = parse_catalog_to_own(data, erc_config)
    save_pydata_to_json_file(own_products, output_path)
    return own_products


if __name__ == "__main__":
    products = run_erc_path()
    print(f"Saved {len(products)} products to {DEFAULT_ERC_OUTPUT}")
