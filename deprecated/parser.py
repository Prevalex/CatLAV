# ERC request return in case of error
from pprint import pprint
from pathlib import Path
from typing import Any

from alib import read_pydata_from_json_str, read_pydata_from_xml_str, read_text_file, save_pydata_to_json_file

ERC_SAMPLE_CAT = "erc.cat.in.json"
ERC_PARSED_CAT = "erc.cat.out.json"
MTI_SAMPLE_CAT = "mti.cat.in.json"
MTI_PARSED_CAT = "mti.cat.out.json"

# ERC is a name of distributor
erc_rq_err_IsError = "IsError"
erc_rq_err_ErrorCode = "ErrorCode"
erc_rq_err_ResultMessages = "ResultMessages"
erc_rq_dat = "Data"
erc_rq_id = "ID"
erc_rq_name = "Name"

# MTI is a name of distributor
mti_rq_Response = "response"
mti_rq_ErrorMsg = "error"
mti_rq_Status = "status"

mti_cat_esd_return_type = "esd_return_type"
mti_cat_variants = "variants"
mti_cat_productgroup_id = "productgroup_id"  # str
mti_cat_mticode = "mticode"  # str
mti_cat_idsupplier = "idsupplier"  # str
mti_cat_model = "model"  # str
mti_cat_prodname = "prodname"  # str
mti_cat_prodname_invoice = "prodname_invoice"  # str
mti_cat_partnum = "partnum"  # str
mti_cat_partno = "partno"  # str
mti_cat_brand = "brand"  # str
mti_cat_reserved = "reserved"  # int as a str
mti_cat_guarantee = "guarantee"  # int as a str
mti_cat_price_usd = "price_usd"  # None
mti_cat_price_uah = "price_uah"  # float as str
mti_cat_price_uah_fdp = "price_uah_fdp"  # float as str
mti_cat_price_uah_order = "price_uah_order"  # float as str
mti_cat_purchase = "purchase"  # str "FOB" or "DDP"
mti_cat_rrp = "rrp"  # str "FOB" or "DDP"
mti_cat_rrp_control = "rrp_control"  # str "Y" or "N"
mti_cat_tnved = "tnved"  # int as a str
mti_cat_barcode = "barcode"  # int as a str
mti_cat_country = "country"  # str
mti_cat_store = "store"  # str ("0"? "1", "3", "более 50", пр.
mti_cat_nds = "nds"  # int or float as a str
mti_cat_related_products = "related_products"
mti_cat_similar_products = "similar_products"
mti_cat_length = "length"
mti_cat_width = "width"
mti_cat_height = "height"
mti_cat_weight = "weight"
mti_cat_volume = "volume"


class CatError(Exception):
    def __init__(self, message):
        super().__init__(message)


def parse_erc_response(json_response:str) -> list[dict] | Any:  # метод переопределяется
    """
    Каталог ERC возвращается как список словарей:
    ============================================
    [
    {....}
    ...
    {....}
    ]

    Ошибка возвращается так:
    =======================
        {
         "IsError": true,
         "ErrorCode": 104,
         "ResultMessages": "Користувача не знайдено, IP:94.125.120.162",
         "Data": null
          }
    """

    python_data = read_pydata_from_json_str(json_response)

    # сначала проверяем ошибку, которую вернул сервер
    if isinstance(
        python_data, dict
    ):  # в случае запроса курса или ошибки ERC возвращает словарь
        if erc_rq_err_IsError in python_data:  # это словарь ошибки?
            if python_data[erc_rq_err_IsError]:
                if erc_rq_err_ErrorCode in python_data:
                    if erc_rq_err_ResultMessages in python_data:
                        raise CatError(
                            f'Ответ: "{python_data[erc_rq_err_ResultMessages]}"\n'
                            f"  Код ответа: {python_data[erc_rq_err_ErrorCode]}"
                        )

    return python_data  # Возвращаем каталог


def parse_mti_response(json_response:str) -> list[dict] | Any:  # метод переопределяется
    """
        MTI не обслуживает запросы на курс. Все цены - в Грн.
        MTI возвращает каталог в следующем формате:
        {
        "response": {
            ...
            "result": {
                ...
                "productgroup": [
                        {
                          "products": {
                            "product": [
                                {продукт},
                                {продукт}
                                ...
                                ]
                ### но если по ключу "product" содержится всего один продукт, то значение ключа будет не
                    список (list) продуктов (dict), а один продукт (dict). ТО есть будет не список словарей,
                    а словарь. (Наверное, это ошибка xml_to_dict.) ####
                            т.е.:
                                ...
                                "products": {
                                "product":  {продукт},

        --------------------

        Если возникла ошибка запроса, сайт возвращает, например:

            {'response': {'error': 'Неверная цифровая подпись',
              'status': '3', # тип str !
              'time': '31.01.2023 17: 00: 48'}}

        Args:
            python_data: ответ сайта, уже преобразованный в данные python
            rq_id: тип запроса из словаря запроса (rq_dic)  -  'rate','cat','grp'
        Returns:
            кортеж (код возврата, список словарей продуктов (или None))

        см. cfg:
            mti_rq_Response = 'response'
            mti_rq_ErrorMsg = 'error'
            mti_rq_RetCode = 'status'

        Ответ на запрос списка категорий выглядит так:
    {
    "root":
        {
        "productsCount": "0",
        "categorieslist":
                        {"category": [
                                    {"@id": "1",
                                     "@parentID": "0",
                                     "#text": "Ноутбуки"},

                                    {"@id": "101",
                                      "@parentID": "1",
                                      "#text": "Ноутбуки"},
    +
                                     ...
                                ],
                        "paramslist": null,
                        "productslist": null
                        }
        }
    }

    """
    python_data = read_pydata_from_json_str(json_response)

    # Сначала проверим на ошибку:
    if isinstance(python_data, dict):
        if mti_rq_Response in python_data:
            if mti_rq_Status in python_data[mti_rq_Response]:
                if python_data[mti_rq_Response][mti_rq_Status] != "1":
                    if mti_rq_ErrorMsg in python_data[mti_rq_Response]:
                        raise CatError(
                            f'Ответ: "{python_data[mti_rq_Response][mti_rq_ErrorMsg]}"\n'
                            f"  Код ответа: {python_data[mti_rq_Response][mti_rq_Status]}\n"
                        )
    # Теперь - запрос каталога
    if isinstance(python_data, dict):
        if mti_rq_Response in python_data:
            if mti_rq_Status in python_data[mti_rq_Response]:
                if python_data[mti_rq_Response][mti_rq_Status] == "1":
                    catalog_list = list()
                    product_groups = python_data["response"]["result"]["productgroup"]
                    for group in product_groups:
                        if isinstance(group["products"]["product"], dict):
                            catalog_list.append(group["products"]["product"])
                        elif isinstance(group["products"]["product"], list):
                            for product in group["products"]["product"]:
                                if not (isinstance(product, dict)):
                                    raise CatError(
                                        f"! Неожиданный тип в списке продуктов. Ожидался словарь."
                                        f" Получен: {type(product)}"
                                    )
                                catalog_list.append(product)
                        else:
                            raise CatError(
                                f"! Неожиданный тип в каталоге. Ожидался список словарей или словарь. "
                                f'Получен: {type(group["products"]["product"])=}'
                            )
                    # Собрали каталог по частям. Проверим его
                    return catalog_list

    raise CatError("Ответ сайта api.mti.ua не распознан.")


if __name__ == "__main__":
    erc_response = read_text_file(ERC_SAMPLE_CAT)
    erc_products = parse_erc_response(erc_response)
    save_pydata_to_json_file(erc_products, 'ERC_PARSED_CAT')

    mti_response = read_text_file(MTI_SAMPLE_CAT)
    mti_products = parse_mti_response(mti_response)
    save_pydata_to_json_file(mti_products, "MTI_PARSED_CAT")






