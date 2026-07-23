# Файл ".env" должен находиться в корне проекта и содержать "секретные переменные":
# asbis_pass=Tr1n1tr0-ASBIS
# asbis_user=a.lepetyuk
# erc_email=olena.solovjanchik@citius.pro
# erc_pass=321654
# mti_id=306434
# mti_key=C655967A-582E-A436-618F-8A63F532036A
# muk_sid=c3b7283b8e47ded511a57a424242ec7b
#
# .env обрабатывается dotenv_values()

from dotenv import dotenv_values

secret_dict = dotenv_values()

aut_list = ['erc_email','erc_pass','mti_id','mti_key','muk_sid','asbis_user','asbis_pass']
err_list = []

for secret in aut_list:
    if secret not in secret_dict:
        err_list.append(secret)
        secret_dict[secret] = ""
if err_list:
    print(f'! Файл .env не содержит значения, необходимые для аутентификации:'
                     f' {", ".join(err_list)} ')

# OWN Authentication
own_mark = 'OWN'
own_uri = f'{own_mark.capitalize()}_Catalog.xlsx'
own_rq_cat_url = f'{own_mark.capitalize()}_Catalog.xlsx'
own_rq_rate_url = None
own_rq_data = None
own_rq_head = None

# ERC Authentication
erc_uri = 'erc.ua'
erc_mark = 'ERC'
erc_rq_cat_url = 'https://connect.erc.ua/connectservice/api/specprice/DoExport'
erc_rq_rate_url = 'https://connect.erc.ua/connectservice/api/specprice/DoExport'
erc_rq_grp_url = 'https://connect.erc.ua/connectservice/api/SpecPrice/GetCategories'
erc_rq_cat_code = 6
erc_rq_rate_code = 7
erc_rq_head = None

erc_email = secret_dict['erc_email']
erc_pass  = secret_dict['erc_pass']

erc_rq_data = \
    {
        "Email": erc_email,
        "Pass": erc_pass,
        "lang": "ua-uk",
        "IsJson": 1
    }


# MTI Authentication
mti_mark = 'MTI'
mti_uri = 'mti.ua'
mti_rq_cat_url = 'https://api.mti.ua'
mti_rq_rate_url = None
mti_rq_grp_url = 'https://products.mti.ua/api/?action=getCatalog&key=Sqceh4xB9PvL'  # получение списка категорий
mti_products_url = 'https://products.mti.ua/'
mti_id = secret_dict['mti_id']
mti_key = secret_dict['mti_key']
mti_rq_head = None
mti_rq_data = """<?xml version="1.0" encoding="UTF-8"?>
<request>
 <type>PRICE</type>
 <time>{time_stamp}</time>
 <company>{company_id}</company>
 <signature>{signature}</signature>
 <params>
  <store_id>{warehouse_id}</store_id>
  <display_variants>true</display_variants>
 </params>
</request>"""

# MUK Authentication
muk_mark = 'MUK'
muk_uri = 'muk.ua'
muk_sid = secret_dict['muk_sid']
muk_rq_cat_url = 'https://api.muk.ua/{}/JSON/PRICE'.format(muk_sid)
muk_rq_grp_url = 'https://api.muk.ua/{}/JSON/CATEGORY'.format(muk_sid)
muk_rq_rate_url = 'https://api.muk.ua/{}/JSON/CURRENCY?LIMIT=1'.format(muk_sid)
muk_rq_data = None
muk_rq_head = None

# ASBIS Authentication
asbis_uri = 'asbis.ua'
asbis_mark = 'ASB'
asbis_user = secret_dict['asbis_user']
asbis_pass = secret_dict['asbis_pass']

asbis_rq_cat_url = ('https://services.it4profit.com/product/ru/508/PriceAvail.xml?USERNAME={}&PASSWORD={}'.
                    format(asbis_user, asbis_pass))

asbis_rq_ext_url = ('https://services.it4profit.com/product/ru/508/ProductList.xml?USERNAME={}&PASSWORD={}'.
                    format(asbis_user, asbis_pass))

asbis_rq_rate_url = None
asbis_rq_data = None
asbis_rq_head = None
