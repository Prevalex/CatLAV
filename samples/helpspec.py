from typing import Any
from pprint import pprint
from alib import read_pydata_from_json_file

PREFIX = 'Erc'
PREFIX = 'Mti'
KEY="addwarrN"
#KEY="price_usd"
#FILE=r'D:\aLX\CodeWorks\Pycharm\Wrk\ReCat\.PyCat.Cat\SRC_MTI_2026-05-30.json'
FILE=r'D:\aLX\CodeWorks\Pycharm\Wrk\ReCat\.PyCat.Cat\SRC_ERC_2026-05-30.json'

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

def gen_enum_fields(data):
    print()
    print(f"class {PREFIX}Key(StrEnum):")
    for key in data.keys():
        print(f'    {key} = "{key}"')
    print()

    print(f'{PREFIX.upper()}_FIELDS = {{ ')
    for key, value in data.items():
        print(spec(PREFIX, key, value))
    print('    }')

def count_none(key:str, datas):

    total_count: int = len(datas)
    match_count: int = 0
    for dic in datas:
        if dic.get(key,None):
            match_count+=1
            print(f'[{match_count}/{total_count}] {key} = "{dic[key]}"')
    print(f"Found: {match_count} not None values for key \"{key}\" in  total {total_count} products")
    return match_count, total_count

def find_none_keys(datas):
    type_dict: dict[str, Any] ={}
    none_keys:set = set()
    #pprint(datas[0])

    for dic in datas:
        for key, value in dic.items():
            typ=value.__class__.__name__
            if key not in type_dict:
                type_dict[key] = []
            if typ not in type_dict[key]:
                type_dict[key].append(typ)

    for key, value in type_dict.items():

        if len(value)>1:
            if 'NoneType' not in value:
                print(f'! ATTENTION: key "{key}" has {len(value)} types, but no NoneType!: {",".join(value)}')
            if len(value)>2:
                print(f'! ATTENTION: key "{key}" has {len(value)} types!: {",".join(value)}')
            for typs in value:
                if typs != 'NoneType':
                    break
            type_dict[key] = f"({','.join(value)})", f"to_{typs}_none"
        else:
            type_dict[key] = value[0], f"to_{value[0]}"
    return type_dict

pprint(find_none_keys(datas), sort_dicts=False)







