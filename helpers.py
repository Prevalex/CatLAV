import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from alib import (prn, curr_date_stamp, short_uid, is_valid_short_uid, is_re_match_of_str, map_dic_to_list,
                  map_dic_to_dic, UNICODE_MIDDLE_DOT)

UID_LEN = 10


def sort_cat_pattern(filename: str|os.PathLike) -> str:
    """
    Возвращает маску (паттерн) для поиска резервной копии файла каталога. Резервная копия - это последняя копия
    файлов каталога, загруженных от источника (дистрибьютора).

    Parameters
    ----------
    back_dir - папка резервного копирования
    filename - имя и путь файла, как он сохранялся в папку каталогов - из этого пути будет выделено имя файла и создан
               шаблон (маска) для поиска в папке резрвного копирования.
               Например, пусть на входе:
               filename = r'D:/CodeWorks/Pycharm/Wrk/PyCat/.PyCat.Cat/DST_ASBIS_2025-10-14.json'
               Тогда на выходе будет создана маска: r'DST_ASBIS_????-??-??.json'
    Returns
    -------
    Шаблон поиска файлов (glob)
    """
    filename = os.path.basename(filename)
    prefix, suffix = os.path.splitext(filename)
    pattern = curr_date_stamp() # 2020-12-22
    pattern_len = len(pattern)
    pattern = re.sub(r'\d', '?', pattern)  # ????-??-??
    return prefix[:-pattern_len] + pattern + suffix


def sorted_cat_files(folder_path: str|os.PathLike, sample_filename: str|os.PathLike)-> list[str]:
    """
    Возвращает список файлов отсортированных по дате (от старых к новым: самый недавний файл - последний в списке),
    которая закодирована в имени файлов вида: {prefix}YYYY-MM-DD.json
    Пример возвращаемого списка:
    [
     'DST_ERC_2025-10-08.json',
     'DST_ERC_2025-10-09.json',
     'DST_ERC_2025-10-13.json'
    ]

    Args:
        folder_path: путь к папке
        sample_filename: образец имени файла каталога с путем или без,
    """
    folder  = Path(folder_path)
    pattern = sort_cat_pattern(sample_filename)

    files = list(folder.glob(pattern))
    if not files:
        print(f"Файлы с маской {pattern} не найдены.")
        return []

    def parse_date_from_filename(filename):
        match = re.search(r'(\d{4}-\d{2}-\d{2})', filename)
        if match:
            try:
                return datetime.strptime(match.group(1), '%Y-%m-%d')
            except ValueError:
                return None
        return None

    # Создаем список с датами
    file_dates = []
    for file in files:
        date = parse_date_from_filename(file.name)
        if date:
            file_dates.append((file, date))

    # Сортируем по дате
    file_dates.sort(key=lambda x: x[1])

    # file_dates состоит из кортежей (filepath, date)
    file_list = [file_date[0].name for file_date in file_dates]
    return file_list


def find_backup_file(back_folder, sample_filename: str|os.PathLike) -> Path|None:
    """
    Ищет резервную копию файла каталога по образцу имени файла. Из образца берется префикс - DST/SRC, имя Каталога
    и склада, а также расширение файла. Дата в имени заменяется на регулярное выражение из знаков вопроса
    Например в ответ на './.cat/DST_MTIW300_2022.10.22.json'
    будет возвращено    './.bak/DST_MTIW300_2022.10.20.json' - если он - последний по дате в имени из сохраненных

    Parameters
    ----------
    back_folder - фолдер, в котором искать
    sample_filename - образец имени с путем или без

    Returns
    -------
    имя файла с путем, если найден или None если не найден
    """
    file_list = sorted_cat_files(back_folder, sample_filename) # Отсортированный список имен без пути. Последний в
                                                               # списке = последний по времени создания (недавний)
    if file_list:
        return Path(os.path.join(back_folder, file_list[-1]))
    else:
        return None

def gen_part_uid(part_disti_code:str, part_disti_feature:Any=None):

    if part_disti_code:
        part_disti_code = str(part_disti_code).strip().upper()
    else:
        part_disti_code = ""

    if part_disti_feature:
        part_disti_feature = str(part_disti_feature).strip().upper()
    else:
        part_disti_feature = ""

    part_uid = short_uid(part_disti_code+part_disti_feature, UID_LEN)
    return part_uid

def create_part_uid_index(cat_id, uid):
    return cat_id + '.' + uid


def create_product_index(cat_id, index):
    """
        Создает поисковый индекс формата mti.w600.123
        Предназначена для того, что бы формат индекса не хардкодился прямо в самом классе каталога

        * см. также cfg.pwh() который косвенно также задает правило формирования начальной части индекса

        Parameters
        ----------
        disti_id - <mark>[.<wh>]
        index - порядковый номер товара в списке каталога (0-...)

        Returns
        -------
        текстовый поисковый индекс
        """
    return cat_id + '.' + str(index)


def create_group_index(cat_id, index):
    return cat_id + ':' + str(index)


def stock_textual(on_stock: bool, on_approach: bool, discount: bool):
    match     bool(on_stock), bool(on_approach), bool(discount):
        case  True,           False,             False: return '+', 'Да'
        case  True,           True,              False: return '*', 'Да, и Ожидается'
        case  True,            _,                True:  return '!', 'Да, уценка'
        case  False,          True,              _:     return '>', 'Нет, но Ожидается'
        case  False,          False,             _:     return '-', 'Нет'
        case  _,                _,               _:     return '?', 'Неизвестно'


def stock_legend():
    _legend = []
    for x in (True, False):
        for y in (False, True):
            for z in (False, True):
                _sym, _txt = stock_textual(x, y, z)
                _sym_legend = f"'{_sym}': {_txt}"
                if _sym_legend not in _legend:
                    _legend.append(_sym_legend)
    return '; '.join(_legend)


def stock_symbol(on_stock: bool, on_approach: bool, discount: bool):
    return stock_textual(on_stock, on_approach, discount)[0]


def stock_string(on_stock: bool, on_approach: bool, discount: bool):
    return stock_textual(on_stock, on_approach, discount)[1]

# Печать информации о продуктах

_i_cat_in_dsc_found: int = 0  # 0:ссылка на объект каталога,
_i_index_in_dsc_found: int = 1  # 1:индекс продукта в каталоге,
_i_price_in_dsc_found: int = 2  # 2: цена net_uah,
_i_match_in_dsc_found: int = 3  # 3: процент совпадения при поиске
_i_total_dsc_indexes: int = _i_match_in_dsc_found + 1 # 4 РАЗМЕР ДЕСКРИПТОРА


def create_match_dsc(cat_obj, prod_index, prod_price:float = 0.0, prod_match_percent:int=1):

    match_dsc = [None] * _i_total_dsc_indexes

    match_dsc[_i_cat_in_dsc_found] = cat_obj #0
    match_dsc[_i_index_in_dsc_found] = prod_index #1
    match_dsc[_i_price_in_dsc_found] = prod_price #2
    match_dsc[_i_match_in_dsc_found] = prod_match_percent #3

    return tuple(match_dsc)


def round_vat(price: float) -> float:
    vat = price / 6
    if price < 50:
        rnd = 2
    elif price < 100:
        rnd = 1
    else:
        rnd = 0
    vat = round(vat, rnd)
    return round(vat*6, rnd)  # round нужен - превратности float в python


def is_ean(code: str) -> bool:
    """
    компактная и надёжная функция на Python, которая проверяет, является ли строка валидным EAN-13 или EAN-8
    (по контрольной сумме):

    Args:
        code: проверяемая строка

    Returns:
        True - если EAN
        False - если нет

    """
    if not isinstance(code, str):
        return False

    code = code.strip()

    if not code.isdigit():
        return False

    length = len(code)

    if length not in (8, 13):
        return False

    digits = [int(d) for d in code]
    check_digit = digits.pop()

    # Для EAN и UPC алгоритм одинаковый,
    # разница только в длине

    weights = [3, 1]

    total = sum(d * weights[i % 2] for i, d in enumerate(reversed(digits)))
    calculated = (10 - (total % 10)) % 10

    return check_digit == calculated

def is_upc(code: str) -> bool:
    """
    компактная и надёжная функция на Python, которая проверяет, является ли строка валидным UPC (12)
    (по контрольной сумме):

    Args:
        code: проверяемая строка

    Returns:
        True - если UPC
        False - если нет

    """
    if not isinstance(code, str):
        return False

    code = code.strip()

    if not code.isdigit():
        return False

    length = len(code)

    if length != 12:
        return False

    digits = [int(d) for d in code]
    check_digit = digits.pop()

    # Для EAN и UPC алгоритм одинаковый,
    # разница только в длине
    weights = [3, 1]

    total = sum(d * weights[i % 2] for i, d in enumerate(reversed(digits)))
    calculated = (10 - (total % 10)) % 10

    return check_digit == calculated



from_utf_map = str.maketrans({
    '\u2011': '-',
    '\xb3': '3',
    '\xa0': ' ',
    '\u202c': '',
    '\u202d': '',
    '\u202e': ''

})


def _str(string: str) -> str:
    """
    Для перекодировки некоторых символов, которые при сохранении в текстовый файл с кодировкой 1251 вызывают Exception
    А также - перекодировка некоторых escape последовательностей в соответствующий символ (сейчас - только &quot
    заменяется на \" - это для МУК)

    Например:
    MTI:    UnicodeEncodeError | 'charmap' codec can't encode character '\u2011'
    Другие символы будут заменены на '?' автоматически благодаря errors='replace' в open(). Эти тоже были бы заменены,
    но мы их обработали для большей читабельности результата



    Parameters
    ----------
    string: str

    Returns
    -------
    str
    """
    string = string.translate(from_utf_map)
    string = string.replace('&quot', '"')

    return string