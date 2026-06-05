import re
from helpers import _str
from .schema import AsbKey

ASB_NO_MIN_ORDER_CATEGORY_LIST = []
ASB_ON_STOCK = ['достаточно', 'мало']

def add_space_before_quote(dic):
    return  re.sub(r'(\")\(', (lambda m: m.group(1) + ' ('), _str(dic[AsbKey.DESCRIPTION]))