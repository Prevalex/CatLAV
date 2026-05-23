from collections.abc import Callable, Hashable
from collections import namedtuple

Entry = namedtuple('entry', ['key', 'typ', 'fun', 'fmt', 'opt'])

class CatConfig:
    def __init__(self, entries:tuple[Entry]) -> None:
        self.key_set = set()   # set of all keys
        self.key_opts = set()  # set of keys, which are optional. Subset of self.key_set
        self.key_typs = {}    # class of key value
        self.key_fmts = {}     # key value format for output or for excel, or anything else
        self.key_cvts = {}      # conversion dictionary contains conversion function for every key to convert key value
        
        def add_key(key):
            if not isinstance(key, Hashable):
                raise TypeError(f"entry key {repr(key)} must be hashable")

            if isinstance(key, str):
                if entry.key.strip() != entry.key:
                    raise ValueError(f"entry key {repr(key)} cannot have leading or trailing whitespace")

                if key.strip() == "":
                    raise ValueError(f"entry key {repr(key)} cannot be empty")

            if key in self.key_set:
                raise ValueError(f"entry key {repr(key)} is already used")

            self.key_set.add(key)

            if entry.opt:
                self.key_opts.add(key)
        
        def add_typ(key, typ):
            if not isinstance(typ, type):
                raise TypeError(f"typ {typ.__class__.__name__} must be type")
            else:
                self.key_typs[key] = typ
            
        def add_fun(key, fun):
            if not isinstance(fun, Callable):
                raise TypeError(f"fun {repr(fun)} must be callable")
            else:
                self.key_cvts[key] = fun

        def add_fmt(key, fmt):
            if not isinstance(fmt, str):
                raise TypeError(f"fmt {repr(fmt)} must be str")
            else:
                self.key_fmts[key] = fmt
            
        def add_opt(key, opt):
            if not isinstance(opt, bool):
                raise TypeError(f"opt {repr(opt)} must be bool")
            else:
                self.key_opts.add(key)



                

            
        
        
        
        for entry in entries:
            if not isinstance(entry, Entry):
                raise TypeError('entry must be an Entry')
            
            
                
                


        
    def add(self, key: str, typ:type, fun:Callable, fmt:str, opt:bool) -> str:
    
        global aca_ordered_LST, aca_part_optional_lst, aca_type_chk_dic, aca_type_cvt_dic, aca_formatter, aca_count
    
        key = key.strip()
        key = key[:CAT_KEYLEN_LIMIT]
    
        # сохраняем ключ в список всех ключей
        aca_ordered_LST.append(key)
    
        # сохраняем ключ в список опциональных ключей
        if optional:
            aca_part_optional_lst.append(key)
    
        # сохраняем функцию преобразования в словарь функций преобразования типов
        aca_type_cvt_dic.update({key: fun})
    
        # сохраняем функцию класс типа аттрибута в словарь типов для isinstance(dic[aca_<attrbute>, type_class)
        aca_type_chk_dic.update({key: typ})
    
        # сохраняем тип ячейки excel в словарь типов
        aca_formatter[ft_col_formatter].update({aca_count: [key, xl_cell_type, type_hint, fun]})
    
        aca_count += 1
        return key