from typing import Any
from pprint import pprint
from alib import read_pydata_from_json_file

PREFIX = 'Erc'
PREFIX = 'Mti'
#KEY="addwarrN"
KEY="price_usd"
FILE=r'D:\aLX\CodeWorks\Pycharm\Wrk\PyCat\.PyCat.Cat\SRC_MTI_2026-05-29.json'
#FILE=r'D:\aLX\CodeWorks\Pycharm\Wrk\PyCat\.PyCat.Cat\SRC_ERC_2026-05-29.json'

# ErcKey.vendorId: FieldSpec(ErcKey.vendorId, str, to_str, xl_cell_type_text, "", False),
def spec(prefix:str, key:str, value:Any):
    if isinstance(value, float):
        fun='to_float'
        typ='float'
        fmt='xl_cell_type_float'
    elif isinstance(value, int):
        fun='to_int'
        typ='int'
        fmt='xl_cell_type_int'
    elif isinstance(value, str):
        fun='to_str'
        typ='str'
        fmt='xl_cell_type_gen'
    elif isinstance(value, bool):
        fun='to_bool'
        typ='bool'
        fmt='xl_cell_type_gen'
    else:
        fun='None'
        typ='Any'
        fmt='xl_cell_type_gen'

    return f'    {prefix}Key.{key}: FieldSpec({prefix}Key.{key}, {typ}, {fun}, {fmt}, "", False),  # {repr(value)}'

cat = read_pydata_from_json_file(FILE)
datas = cat["prod_list"]
data = datas[0]

print()
print(f"class {PREFIX}Key(StrEnum):")
for key in data.keys():
    print(f'    {key} = "{key}"')
print()

print(f'{PREFIX.upper()}_FIELDS = {{ ')
for key, value in data.items():
    print(spec(PREFIX, key, value))
print('    }')

total_count: int = len(datas)
match_count: int = 0
for dic in datas:
    if dic.get(KEY,None):
        match_count+=1
        print(f'[{match_count}/{total_count}] {KEY} = "{dic[KEY]}"')
print(f"Found: {match_count} not None values for key \"{KEY}\" in  total {total_count} products")





