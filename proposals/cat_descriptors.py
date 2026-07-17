import cat_authentication as aut

from alib.web_io import RqData
from alib.web_io import (RQ_WEB,        # "web"
                         RQ_WEB_GET,    # "get"
                         RQ_WEB_POST,   # "post"

                         RQ_FILE,       # "file"
                         RQ_FILE_JSON,  # "json"
                         RQ_FILE_XLSX,  # "xlsx"
                         RQ_FILE_CSV_LIST,  # "csv_list"

                         RQ_FMT_ANY,    # "any"
                         RQ_FMT_JSON,   # "json"
                         RQ_FMT_XML,     # "xml"
                         )

from proposals.cat_common import Descriptor

_ = RQ_FILE_JSON

from cat_common import qid_cur, qid_cat, qid_grp,qid_ext
from cat_processors import prepare_erc_data_request, prepare_mti_data_request


def wh_for_id(warehouse_name):
    """ returns '' if warehouse is not provided, else wh prefixed with dot
        used to form a complete ID (mark.wh of just mark - MTI.W600 or MTI) """
    if warehouse_name == '':
        return warehouse_name
    else:
        return '.' + warehouse_name

safe_char_map = str.maketrans({
    '\u2011': '-',
    '\xb3': '3',
    '\xa0': ' ',
    '\u202c': '',
    '\u202d': '',
    '\u202e': ''
})

def to_safe_char(string: str) -> str:
    """
    Для перекодировки некоторых символов, которые при сохранении в текстовый файл вызывают exception кодировки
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
    string = string.translate(safe_char_map)
    string = string.replace('&quot', '"')

    return string

    #string = string.replace('\u2011', '-')  # 'NON-BREAKING HYPHEN' (U+2011)
    #string = string.replace('\xb3', '3')  # 'SUPERSCRIPT THREE' (U+00B3)

    #string = string.replace('\u202c', '')  # 'POP DIRECTIONAL FORMATTING' (U+202C)
    #string = string.replace('\u202d', '')  # 'LEFT-TO-RIGHT OVERRIDE' (U+202D)
    #string = string.replace('\u202e', '')  # #RIGHT - TO - LEFT OVERRIDE (U+202E)

    #return string


""" ============================================== ERC SECTION ============================================== """
erc_mark = aut.erc_mark

# erc_no_min_order_category_list = ["103.05.05.01", "103.05.05.02", "103.05.04.03", ]
# erc_int_desc_url_pattern = r'https://connect.erc.ua/dsk.aspx?w={}'
# ERC Rate request RQ Code and dict keys

"""
class RqData:
    qid=Any = None
    srv: str = RQ_WEB
    typ: str = RQ_WEB_GET
    uri: str = ""
    dat: Any = None
    hdr: Any = None
    fmt: str = RQ_FMT_ANY
    timeout: float | None = None
    fallback: RqFallback | None = None
"""

erc_cat_rq = RqData(
    qid=qid_cat,
    srv=RQ_WEB,
    typ=RQ_WEB_POST,
    fmt=RQ_FMT_JSON,
    uri=aut.erc_rq_cat_url,
    dat=aut.erc_rq_data | {'Infotype': aut.erc_rq_cat_code},
    hdr=aut.erc_rq_head
)

erc_rate_rq = RqData(
    qid=qid_cur,
    srv=RQ_WEB,
    typ=RQ_WEB_POST,
    fmt=RQ_FMT_JSON,
    uri=aut.erc_rq_rate_url,
    dat=aut.erc_rq_data | {'Infotype': aut.erc_rq_rate_code},
    hdr=aut.erc_rq_head
)

erc_grp_rq = RqData(
    qid=qid_grp,
    srv=RQ_WEB,
    typ=RQ_WEB_POST,
    fmt=RQ_FMT_JSON,
    uri=aut.erc_rq_grp_url,
    dat=aut.erc_rq_data,
    hdr=aut.erc_rq_head
)

erc_ext_rq = RqData(
    qid=qid_ext,
    srv=RQ_FILE,
    typ=RQ_FILE_CSV_LIST,
    fmt=RQ_FMT_ANY,
    uri="ERC_Add_Groups.csv",
    dat=None,
    hdr=None
)

ERC = Descriptor(
    active=True,
    mark=erc_mark,
    wh='',
    rate_rq=erc_rate_rq,
    grp_rq=erc_grp_rq,
    cat_rq=erc_cat_rq,
    ext_rq=erc_ext_rq,
    preprocessor=prepare_erc_data_request
)

""" ============================================== MTI SECTION ============================================== """
mti_mark = aut.mti_mark

mti_cat_rq = RqData(
    qid=qid_cat,
    srv=RQ_WEB,
    typ=RQ_WEB_POST,
    fmt=RQ_FMT_XML,
    uri=aut.mti_rq_cat_url,
    dat=aut.mti_rq_data,
    hdr=aut.mti_rq_head
)

mti_grp_rq = RqData(
    qid=qid_grp,
    srv=RQ_WEB,
    typ=RQ_WEB_GET,
    fmt=RQ_FMT_XML,
    uri=aut.mti_rq_grp_url,
    dat=None,
    hdr=None
)

mti_ext_rq = RqData(
    qid=qid_ext,
    srv=RQ_FILE,
    typ=RQ_FILE_CSV_LIST,
    fmt=RQ_FMT_ANY,
    uri="MTI_Add_Groups.csv",
    dat=None,
    hdr=None
)


mti_rate_rq = None

MTI = Descriptor(
    active=True,
    mark=mti_mark,
    wh='',
    default_wh="W600",  # что б не городить каждый раз 'MTI.W600', а ссылаться просто на 'MTI', в т.ч в именах файлов и
                        # индексах продуктов
    rate_rq=mti_rate_rq,
    grp_rq=mti_grp_rq,
    cat_rq=mti_cat_rq,
    ext_rq=mti_ext_rq,
    preprocessor=prepare_mti_data_request
)

MTIW300 = Descriptor(
    active=False,
    mark=mti_mark,
    wh='W300',
    rate_rq=mti_rate_rq,
    grp_rq=mti_grp_rq,
    cat_rq=mti_cat_rq,
    ext_rq=mti_ext_rq,
    preprocessor=prepare_mti_data_request
)

MTIW600 = Descriptor(
    active=False,
    mark=mti_mark,
    wh='W600',
    rate_rq=mti_rate_rq,
    grp_rq=mti_grp_rq,
    cat_rq=mti_cat_rq,
    ext_rq=mti_ext_rq,
    preprocessor=prepare_mti_data_request
)

""" ============================================== MUK SECTION ============================================== """

muk_mark = aut.muk_mark

muk_cat_rq = RqData(
    qid=qid_cat,
    srv=RQ_WEB,
    typ=RQ_WEB_POST,
    fmt=RQ_FMT_JSON,
    uri=aut.muk_rq_cat_url,
    dat=aut.muk_rq_data,
    hdr=aut.muk_rq_head
)

muk_rate_rq = RqData(
    qid=qid_cur,
    srv=RQ_WEB,
    typ=RQ_WEB_POST,
    fmt=RQ_FMT_JSON,
    uri=aut.muk_rq_rate_url,
    dat=aut.muk_rq_data,
    hdr=aut.muk_rq_head
)

muk_grp_rq = RqData(
    qid=qid_grp,
    srv=RQ_WEB,
    typ=RQ_WEB_POST,
    fmt=RQ_FMT_JSON,
    uri=aut.muk_rq_grp_url,
    dat=aut.muk_rq_data,
    hdr=aut.muk_rq_head
)

muk_ext_rq = None

MUK = Descriptor(
    active=True,
    mark=muk_mark,
    wh='',
    rate_rq=muk_rate_rq,
    grp_rq=muk_grp_rq,
    cat_rq=muk_cat_rq,
    ext_rq=muk_ext_rq,
)

""" ============================================== OWN CAT SECTION ============================================== """
own_mark = aut.own_mark

own_cat_rq = RqData(
    qid=qid_cat,
    srv=RQ_FILE,
    typ=RQ_FILE_XLSX,
    fmt=RQ_FMT_ANY,
    uri=aut.own_rq_cat_url,
    dat=aut.own_rq_data,
    hdr=aut.own_rq_head
)
own_rate_rq = None
own_grp_rq = None
own_ext_rq = None

OWN = Descriptor(
    active=False,
    mark=own_mark,
    wh='',
    rate_rq=own_rate_rq,
    grp_rq=own_grp_rq,
    cat_rq=own_cat_rq,
    ext_rq=own_ext_rq,
)

""" ============================================== ASBIS SECTION ============================================== """
asb_mark = aut.asbis_mark

#   ret - dictionary, returned by catalog or created from catalog response
asbis_cat_rq = RqData(
    qid=qid_cat,
    srv=RQ_WEB,
    typ=RQ_WEB_GET,
    fmt=RQ_FMT_XML,
    uri=aut.asbis_rq_cat_url,
    dat=aut.asbis_rq_data,
    hdr=aut.asbis_rq_head
)

asbis_ext_rq = RqData(
     qid=qid_ext,
    srv=RQ_WEB,
    typ=RQ_WEB_GET,
    fmt=RQ_FMT_XML,
    uri=aut.asbis_rq_ext_url,
    dat=aut.asbis_rq_data,
    hdr=aut.asbis_rq_head
)

asbis_grp_rq = None
asbis_rate_rq = None

ASBIS = Descriptor(
    active=True,
    mark=asb_mark,
    wh='',
    rate_rq=asbis_rate_rq,
    grp_rq=asbis_grp_rq,
    cat_rq=asbis_cat_rq,
    ext_rq=asbis_ext_rq,
)
