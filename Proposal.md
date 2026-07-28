папка supplier\_config/ содержит конфигурации поставщиков.



возьмем в качестве примера поставщика mti. Его конфигурация описана в supplier\_config/mti



schema.py содержит:

&#x09;

* SUPPLIER\_NAME = "mti"
* class SupplierKey(StrEnum):  # Это ключи словаря товара
* SUPPLIER\_FIELDS # Это описание ключей словаря товара и способ приведение типов значений по каждому из ключей
* supplier\_descriptor = ProductDescriptor(SUPPLIER\_FIELDS) - объект дескриптора продукта

