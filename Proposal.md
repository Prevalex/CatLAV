папка supplier\_config/ содержит конфигурации поставщиков.



возьмем в качестве примера поставщика mti. Его конфигурация описана в supplier\_config/mti



***schema.py*** содержит:

&#x09;

* SUPPLIER\_NAME = "mti" # Имя поставщика
* class SupplierKey(StrEnum):  # Это ключи словаря товара
* SUPPLIER\_FIELDS # Это описание ключей словаря товара и способ приведение типов значений по каждому из ключей
* supplier\_descriptor = ProductDescriptor(SUPPLIER\_FIELDS) # объект дескриптора продукта



***mapping.py*** cодержит:



supplier\_to\_own # словарь (mapping) который описывет спсоб отображения словаря продукта поставщика на глобальный (owm) словарь описания продукта





***transport.py*** cодержит:



MTI\_CATALOG\_XML - специфичный только для mti xml-шаблон запроса к веб-серверу (аргумент data в requests.request())

prepare\_catalog\_variables() - специфичная только для mti функція подготовки некоторых полей запроса к веб-серверу



REQUESTS - словарь с ключами "catalog", "groups"  (всего возможны 4 значения: ResponseKind = Literal\["catalog", "groups", "currency", "extended"])

&#x20;

