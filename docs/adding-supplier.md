# Добавление поставщика

Поставщик добавляется в application config package. Общий engine не должен
получать ветвления по supplier name.

## Обычная структура

```text
application/supplier_config/<supplier>/
├── __init__.py    # собирает и экспортирует supplier_config
├── transport.py   # источники, request rules и credential placeholders
├── schema.py      # supplier keys, FieldSpec и descriptor
├── mapping.py     # supplier record → application record
└── helpers.py     # необязательные supplier-specific функции
```

Общая целевая схема временного приложения находится в
`application/supplier_config/common.py`.

## Порядок работы

### 1. Создать package

Создайте package вручную либо сгенерируйте начальную заготовку:

```powershell
python tools\codegen.py --tag supplier --input path\to\products.json --out application\supplier_config
```

Input должен быть JSON list товаров или object с ключом `prod_list`.
Supplier tag нормализуется в lowercase. Существующие файлы не перезаписываются
без `--force`.

Значения `0`/`1` по умолчанию выводятся как integers. Поля, которые должны
стать boolean, перечисляются явно:

```powershell
python tools\codegen.py --tag supplier --input path\to\products.json --out application\supplier_config --bool-fields monitor,stock
```

Генератор создаёт начальные `__init__.py`, `schema.py`, `mapping.py` и request
stub с application-owned `ResponseKind.catalog` и `ResponseKind.groups`.
Эти members должны быть объявлены приложением. Результат нужно проверить по
реальному контракту поставщика.

### 2. Описать supplier schema

```python
SUPPLIER_NAME = "supplier"


class SupplierKey(StrEnum):
    code = "code"
    name = "name"


SUPPLIER_FIELDS = {
    SupplierKey.code: FieldSpec(
        SupplierKey.code,
        str,
        to_str,
        xl_cell_type_text,
        "",
        False,
    ),
    SupplierKey.name: FieldSpec(
        SupplierKey.name,
        str,
        to_str,
        xl_cell_type_text,
        "",
        False,
    ),
}

supplier_descriptor = ProductDescriptor(SUPPLIER_FIELDS)
```

Используйте явное `SUPPLIER_NAME`, а не историческое неоднозначное имя `TAG`.

### 3. Описать mapping

```python
supplier_to_own = {
    OwnKey.PartNum: lambda record: record[SupplierKey.code],
    OwnKey.PartName: lambda record: record[SupplierKey.name],
}
```

Простые правила остаются в mapping dictionary. Нетривиальные business rules
оформляются именованными функциями в `mapping.py` или `helpers.py`.

### 4. Описать transport

```python
from application.response_kinds import ResponseKind


REQUESTS = {
    "supplier_price": {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "GET",
        "url": "https://supplier.example/api/catalog",
        "response_format": "json",
        "params": {"token": "{supplier_token}"},
        "required_variables": ("supplier_token",),
        "timeout": 120,
    },
}
```

Полный контракт HTTP/file rules, placeholders, calculated values и decoders
находится в [configuration.md](configuration.md). Не переносите credentials,
`.env`, TLS или retry policy в supplier package.

### 5. Собрать supplier config

```python
from application.response_kinds import ResponseKind

from .mapping import supplier_to_own
from .schema import SUPPLIER_NAME, supplier_descriptor
from .transport import REQUESTS


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {...},
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$.path.to.products[*]",
        },
        ResponseKind.groups: {
            "kind": "groups",
            "path": "$.path.to.groups[*]",
            "transform": {...},
        },
    },
    "mappings": {
        ResponseKind.catalog: {
            "source_descriptor": supplier_descriptor,
            "mapping": supplier_to_own,
        },
    },
    "requests": REQUESTS,
}
```

`error` нужен только поставщику, который кодирует ошибку внутри формально
успешного response body. Request ID выбирает transport; parser и mapping
выбираются по явно заданному `response_kind`.

Kind должен находиться в application vocabulary, переданном
`CatLAVSettings.response_kinds`. Registry проверит это при регистрации.
Request ID в этот vocabulary не входит: назовите его по назначению конкретного
endpoint или file source. Он может совпасть с kind, отличаться от него либо
разделять один kind с другими request IDs.

### 6. Зарегистрировать

Ручная правка registry не нужна, если package является непосредственным child
пакета из `CatLAVSettings.supplier_packages` и экспортирует
`supplier_config`.

Для standalone config используйте `supplier_modules`. Полный lifecycle
регистрации описан в [application-setup.md](application-setup.md).

### 7. Добавить samples и tests

Добавьте минимальные сокращённые ответы в `application/samples/` и тесты,
которые отдельно фиксируют:

1. подготовленный method, URL/path, params/body и headers;
2. decoding реального формата;
3. extraction и transforms parser-а;
4. descriptor conversion и mapping;
5. типовую supplier-level ошибку;
6. повторный вызов или overwrite semantics, если они существенны.

HTTP unit tests используют fake client либо сохранённый offline replay.
Real web smoke запускается отдельно; см.
[application-setup.md](application-setup.md).

## Инварианты

- `catlav/` не знает имени нового поставщика.
- Supplier-specific правила остаются в config package приложения.
- Каждый request явно объявляет `response_kind`.
- Request ID и response kind именуются приложением независимо; совпадение
  строк не является связью.
- Parser и mapping адресуются по kind, не по request ID.
- Input supplier records не изменяются conversion pipeline.
- Persisting, backups, scheduling и output folders принадлежат приложению.
