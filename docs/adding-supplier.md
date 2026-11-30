# Добавление поставщика

Поставщик добавляется в application config package. Общий engine не должен
получать ветвления по supplier name.

## Обычная структура

```text
my_application/catalog_config/suppliers/<supplier>/
├── __init__.py    # собирает и экспортирует supplier_config
├── transport.py   # источники, request rules и credential placeholders
├── schema.py      # supplier keys, FieldSpec и descriptor
├── mapping.py     # supplier record → application record
└── helpers.py     # необязательные supplier-specific функции
```

Общая целевая схема принадлежит приложению; при этой layout она находится в
`my_application/catalog_config/schema.py`.

## Порядок работы

Команда `catlav-scaffold` устанавливается вместе с distribution `catlav`:

```powershell
python -m pip install catlav
catlav-scaffold --help
```

При разработке из checkout используйте `python -m pip install -e .`.
`python -m catlav_scaffold` является равнозначным entry point.

До генерации создайте importable application package, включая пустые
`__init__.py` в `catalog_app/`, `catalog_config/` и позднее в `suppliers/`.
Scaffold создаёт own schema либо один supplier child package, но намеренно не
принимает решений о полном application layout, runtime composition и
vocabularies.

### 1. Создать или обновить own-модель

Own-модель принадлежит приложению и создаётся один раз независимо от числа
поставщиков. Начальную заготовку можно получить из JSON-каталога, уже
преобразованного в own format:

```powershell
catlav-scaffold own --input path\to\own-catalog.json --out catalog_app\catalog_config\schema.py
```

Input может быть JSON list товаров либо object с ключом `prod_list`.
Генератор создаёт `OwnKey`, `OWN_FIELDS` и `own_descriptor`.

Каждый inferred type намеренно помечается английским комментарием
`TODO: inferred type; verify against the data contract.`. Образец данных не
является полным контрактом, поэтому автор приложения обязан проверить типы,
optional semantics и metadata.

Числоподобные строки остаются строками: генератор не превращает коды, EAN/UPC
и другие identifiers в числа без явного `--field-type FIELD=TYPE`.

Если рабочий `catalog_config/schema.py` уже существует, command `own` повторно
не запускается. Supplier generation импортирует `OwnKey` из этого module как
канонический список mapping targets, но не изменяет его. Поэтому module должен
быть доступен из текущего Python environment, а его импорт не должен создавать
runtime или выполнять I/O.

`--own-module` — dotted Python import name, а не путь к файлу. Для показанной
root layout запускайте CLI из корня проекта:

```powershell
--own-module catalog_app.catalog_config.schema
```

Если application package находится под `src/`, сначала установите само
приложение в активный environment, обычно `python -m pip install -e .`. После
этого тот же dotted name разрешается стандартным Python import mechanism.

### 2. Объявить application vocabularies

До генерации первого supplier package создайте рядом с own schema два
application-owned vocabulary modules:

```python
# catalog_app/catalog_config/request_ids.py
from enum import StrEnum


class RequestId(StrEnum):
    catalog = "catalog"


REQUEST_IDS: tuple[RequestId, ...] = tuple(RequestId)
```

```python
# catalog_app/catalog_config/response_kinds.py
from enum import StrEnum


class ResponseKind(StrEnum):
    catalog = "catalog"


RESPONSE_KINDS: tuple[ResponseKind, ...] = tuple(ResponseKind)
```

`catlav-scaffold own` создаёт только own schema: состав vocabularies требует
прикладного решения и не выводится из sample. Перед supplier generation в них
должны существовать members, выбранные через `--request-id` и
`--response-kind`.

### 3. Создать supplier package

Для обычной генерации нужны исходный supplier catalog и готовая own schema:

```powershell
catlav-scaffold supplier `
    --name supplier `
    --input path\to\source-catalog.json `
    --own-module catalog_app.catalog_config.schema `
    --out catalog_app\catalog_config\suppliers
```

Supplier name нормализуется в lowercase package name. Генератор создаёт `__init__.py`,
`schema.py`, `mapping.py` и `transport.py`. Существующие файлы не
перезаписываются без `--force`.

По `--own-module catalog_app.catalog_config.schema` scaffold выводит соседние
modules `catalog_app.catalog_config.request_ids` и
`catalog_app.catalog_config.response_kinds`. Поэтому generated `transport.py`
сразу использует `RequestId.catalog` и `ResponseKind.catalog`, а generated
`__init__.py` адресует parser и mapping через `ResponseKind.catalog`.

Если vocabularies лежат не рядом с own schema, укажите их явно:

```powershell
catlav-scaffold supplier ... `
    --request-ids-module my_app.contracts.request_ids `
    --response-kinds-module my_app.contracts.response_kinds
```

Generated transport содержит исполняемый file request с runtime placeholder
`{supplier_catalog_file}`. Это позволяет проверить loading и parsing на том же
сохранённом каталоге, а после завершения mapping — полный pipeline. Затем
transport осознанно заменяется на HTTP или другой file source.

Без `--join` transformed own catalog не нужен. Для каждого member фактического
`OwnKey` generated mapping получает комментарий
`TODO: mapping requires implementation.` и функцию, явно поднимающую
`NotImplementedError` при преждевременном использовании.

#### Необязательный paired mapping inference

`--own-input`, `--own-product-list-key` и `--join` относятся только к
необязательному поиску прямых mappings. Если уже существует transformed
own-каталог того же supplier snapshot и товары можно связать устойчивым
уникальным ключом, передайте пару явно:

```powershell
catlav-scaffold supplier `
    --name supplier `
    --input path\to\source-catalog.json `
    --own-input path\to\own-catalog.json `
    --join SupplierCode=OwnCode `
    --own-module catalog_app.catalog_config.schema `
    --out catalog_app\catalog_config\suppliers
```

`--join` требует `--own-input`; `--own-input` без `--join` отклоняется. Если
список own products находится не в стандартном `prod_list`, дополнительно
укажите, например, `--own-product-list-key products`. Эта опция не относится к
обычному режиму без paired catalog.

Порядок строк может различаться, а source catalog может содержать товары,
отфильтрованные из own catalog. Но каждый own product должен найти ровно один
source product; значения join fields должны быть непустыми и уникальными.

Генератор записывает direct mapping только когда ровно одно source field имеет
точно такие же Python values во всех связанных парах. Даже такая строка
помечается `TODO: inferred mapping; verify against the business rules.`.
Неоднозначные, вычисляемые и нормализуемые mappings остаются незаполненными.
Если устойчивого уникального join нет, не создавайте own-input специально и не
подбирайте join искусственно: запустите обычный режим и заполните mappings
вручную по готовым `OwnKey`/`SupplierKey` заготовкам.

Поля верхнего уровня source или paired own catalog рядом с product list
читаются как header metadata, но не участвуют в генерации descriptor или
mapping. Текущий mapping contract получает один product record, а не заголовок
каталога.

JSON numbers `0`/`1` выводятся как integers. Строковые поля, которые должны
стать boolean, перечисляются явно:

```powershell
catlav-scaffold supplier ... --bool-fields monitor,stock
```

`--response-kind` и `--request-id` задают независимые application-owned enum
members generated request. По умолчанию для обоих используется `catalog`.
Значения должны быть canonical lowercase Python identifiers, например
`daily_price`, но не `daily-price`. Scaffold импортирует только `--own-module`
для чтения `OwnKey`; наличие request/response members проверяется при импорте
generated config и application contract tests.
Generated config не предполагает наличие `groups`: category request и parser
добавляются только при наличии соответствующего источника и контракта.

### 4. Проверить supplier schema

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

### 5. Завершить mapping

```python
supplier_to_own = {
    OwnKey.PartNum: lambda record, context: record[SupplierKey.code],
    OwnKey.PartName: lambda record, context: record[SupplierKey.name],
}
```

Простые правила остаются в mapping dictionary. Нетривиальные business rules
оформляются именованными функциями в `mapping.py` или `helpers.py`.

### 6. Описать production transport

```python
from application.catalog_config.request_ids import RequestId
from application.catalog_config.response_kinds import ResponseKind


REQUESTS = {
    RequestId.catalog: {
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

### 7. Проверить собранный supplier config

```python
from application.catalog_config.response_kinds import ResponseKind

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
Request ID в response vocabulary не входит. Для текущего application выберите
member из `RequestId`; если требуется новое имя конкретного endpoint или file
source, сначала добавьте его в application request vocabulary. Оно может
совпасть с kind, отличаться от него либо разделять один kind с другими request
IDs.

### 8. Зарегистрировать

Ручная правка registry не нужна, если package является непосредственным child
пакета из `CatLAVSettings.supplier_packages` и экспортирует
`supplier_config`.

Для standalone config используйте `supplier_modules`. Полный lifecycle
регистрации описан в [application-setup.md](application-setup.md).

### 9. Добавить samples и tests

Добавьте минимальные сокращённые ответы в application-owned `samples/` и тесты,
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
- Request keys приложения объявлены в его `RequestId` либо другом собственном
  vocabulary.
- Каждый request явно объявляет `response_kind`.
- Request ID и response kind именуются приложением независимо; совпадение
  строк не является связью.
- Parser и mapping адресуются по kind, не по request ID.
- Input supplier records не изменяются conversion pipeline.
- Persisting, backups, scheduling и output folders принадлежат приложению.
