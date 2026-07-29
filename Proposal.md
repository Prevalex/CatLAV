# Историческое предложение о supplier config

> Этот файл описывает раннюю форму проекта и не является канонической
> документацией текущего API. Актуальные термины и контракт находятся в
> [глоссарии](docs/glossary.md) и
> [конфигурации](docs/configuration.md).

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



`REQUESTS` — словарь request rules. Его ключи являются свободно выбранными
application request IDs, например `"catalog"`, `"daily_price"` или
`"categories_tree"`. Внутри каждого rule отдельно указывается
`response_kind`.

Request ID и response kind — независимые имена: первое выбирает конкретный
transport rule, второе описывает семантику ответа и адресует parser/mapping.
Response vocabulary также принадлежит application и не ограничен старым
library `Literal`.

&#x20;

