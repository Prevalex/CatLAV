from alib import read_pydata_from_json_file, apply_cvt_dict_to_dicts, map_dic_to_dic, save_pydata_to_json_file

from catalog_erc import erc_cvt, erc
from supplier_config import erc_config
from supplier import parse_response

response = r"D:\aLX\CodeWorks\Pycharm\Wrk\PyCat\.PyCat.Tmp\$ERC_CAT.json"
type_map = erc.dict_view(key="key", value="fun")

data = read_pydata_from_json_file(response)
parsed = parse_response(data, "cat", erc_config)

plist = parsed

apply_cvt_dict_to_dicts(plist, type_map)

for product in plist:
    map_dic_to_dic(product, erc_cvt)

save_pydata_to_json_file(plist, "ERC_DST.json")


