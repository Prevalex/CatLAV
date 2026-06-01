from typing import Any
from pprint import pprint
from alib import read_pydata_from_json_file
from pathlib import Path

tag = 'Erc'
PATH=r'D:\aLX\CodeWorks\Pycharm\Wrk\ReCat\.PyCat.Cat'
fdate='2026-05-30'

files = {
    'Asb':f'SRC_ASB_{fdate}.json',
    'Erc':f'SRC_ERC_{fdate}.json',
    'Mti':f'SRC_MTI_{fdate}.json',
    'Muk':f'SRC_MUK_{fdate}.json',
}

def types_and_funs(datas):
    type_dict: dict[str, Any] = {}
    none_keys: set = set()
    # pprint(datas[0])

    for dic in datas:
        for key, typs in dic.items():
            typ = typs.__class__.__name__
            if key not in type_dict:
                type_dict[key] = []
            if typ not in type_dict[key]:
                type_dict[key].append(typ)

    for key, typs in type_dict.items():
        has_none = False

        if len(typs) > 2:
            raise TypeError(f"Found more than 2 types for key {key}: {typs}")

        if  len(typs) == 2:
            if "NoneType" not in typs:
                raise TypeError(f"Found no None type for key {key}: {typs}")
            else:
                has_none = True
                typs.remove('NoneType')
                typ = typs[0]
        else:
            typ = typs[0]

        if typ == 'NoneType':
           fun = 'None'
        elif has_none:
             fun = f"to_{typ}_none"
             typ = f'({typ}, NoneType)'

        else:
            fun = f"to_{typ}"

        type_dict[key] = (typ, fun)

    return type_dict

# ErcKey.vendorId: FieldSpec(ErcKey.vendorId, str, to_str, xl_cell_type_text, "", False),
def spec(tag:str, types:dict, key:str, value:Any):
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

    return f'    {tag}Key.{key}: FieldSpec({tag}Key.{key}, {typ}, {fun}, {fmt}, "", False),  # {repr(value)}'

def gen_enum_fields(data):
    enum_list = ['']
    enum_list.append(f"class {tag}Key(StrEnum):")

    for key in data.keys():
        enum_list.append(f'    {key} = "{key}"')

    enum_list.append('')
    print(f'{tag.upper()}_FIELDS = {{ ')
    for key, value in data.items():
        print(spec(tag, key, value))
    print('    }')



filename = PATH / Path(files[tag])

cat = read_pydata_from_json_file(filename)
datas = cat["prod_list"]
data = datas[0]

pprint(types_and_funs(datas), sort_dicts=False)







