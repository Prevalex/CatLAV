# Конфигурация CatLAV

Здесь находится канонический контракт transport rules, parser rules и mapping
rules. Общий поток выполнения показан отдельно в
[data-flow.md](data-flow.md), а точные значения терминов — в
[glossary.md](glossary.md).

Минимальные работающие конфигурации находятся в
[offline examples](../examples/README.md).

## Структура supplier config

Приложение собирает знания о поставщике в одном mapping:

```python
from application.catalog_config.response_kinds import ResponseKind


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {...},
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$.products[*]",
        },
        ResponseKind.groups: {
            "kind": "groups",
            "path": "$.categories[*]",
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

Каждая секция отвечает только за свой этап:

- `requests` выбирает источник, формирует запрос и декодирует ответ;
- `error` описывает supplier-level ошибку внутри успешного HTTP-ответа;
- `parsers[response_kind]` извлекает и при необходимости преобразует записи;
- `mappings[response_kind]` валидирует записи descriptor-ом и формирует
  прикладное представление.

Наличие parser и mapping определяется конфигурацией, а не именем kind.

## Два пространства имён: request ID и response kind

Ключи `REQUESTS` — прикладные request IDs. CatLAV не придаёт им встроенного
смысла и не требует от произвольного приложения объявлять их в общем enum:

```python
raw_data = fetch_response("daily_price", supplier_config)
```

Каждое правило отдельно объявляет один из response kinds, заданных приложением
через `CatLAVSettings.response_kinds`. Library не содержит фиксированного
списка ни request IDs, ни response kinds. Текущее application поддерживает
собственный `RequestId`, чтобы supplier configs и прикладные вызовы
использовали заранее объявленные имена. Этот vocabulary не передаётся в
library settings.

Request ID выбирает transport rule. `response_kind` связывает его с
необязательными стадиями parsing и mapping:

- `fetch_response()` требует только request rule;
- `fetch_and_parse_response()` также требует `parsers[response_kind]`;
- `fetch_and_map_response()` также требует `mappings[response_kind]`.

`response_kind` — семантический ключ, а не переключатель алгоритма engine.
Имя kind не определяет глубину обработки.

Application независимо именует обе координаты. Один response kind можно
использовать для нескольких вариантов получения одинаковой по смыслу
информации:

```python
REQUESTS = {
    "daily_price": {
        "response_kind": ResponseKind.catalog,
        # HTTP endpoint полного прайса
    },
    "warehouse_stock": {
        "response_kind": ResponseKind.catalog,
        # другой endpoint, но та же семантика результата
    },
    "category_tree": {
        "response_kind": ResponseKind.groups,
    },
}
```

CatLAV не выводит kind из request ID и не выводит request ID из kind. Поэтому
совпадающие имена не создают связи, а разные имена не требуют adapter-а.

Текущее приложение объявляет описательные request IDs в `RequestId`; часть из
них совпадает с kinds только ради удобства:

| Request ID | `response_kind` | Данные |
| --- | --- | --- |
| `catalog` | `catalog` | товары |
| `groups` | `groups` | таксономия категорий |
| `currency` | `rate` | курсы поставщика |

Текущее приложение отдельно объявляет response kinds `catalog`, `groups`,
`extended`, `rate`.
Request ID `currency` специально отличается от kind `rate`: это соглашение
приложения, а не требование библиотеки.

## Transport rule

Каждое значение в `REQUESTS` является одним request rule. Для помощи IDE и
статической проверке библиотека экспортирует `RequestRule` `TypedDict`:

```python
from application.catalog_config.request_ids import RequestId
from application.catalog_config.response_kinds import ResponseKind
from catlav import RequestRule

REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "GET",
        "url": "https://supplier.example/api/catalog",
        "response_format": "json",
    },
}
```

`RequestRule.response_kind` имеет тип `str`, поэтому application `StrEnum`
подходит без library-owned `Literal`. Registry проверяет принадлежность enum
application vocabulary при регистрации; runtime engine validation остаётся
защитой для config mappings, переданных напрямую.

### Generated transport и application vocabularies

Команда `catlav-scaffold supplier` создаёт конфигурацию в строгом application
стиле. При обычной структуре достаточно передать own module:

```powershell
catlav-scaffold supplier `
    --name supplier `
    --input path\to\source.json `
    --own-module catalog_app.catalog_config.schema `
    --out catalog_app\catalog_config\suppliers
```

Из `catalog_app.catalog_config.schema` автоматически выводятся соседние
modules:

```text
catalog_app.catalog_config.request_ids     → RequestId
catalog_app.catalog_config.response_kinds  → ResponseKind
```

Generated transport использует enum members, а не повторяет строки:

```python
from catalog_app.catalog_config.request_ids import RequestId
from catalog_app.catalog_config.response_kinds import ResponseKind


REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "file",
        ...
    },
}
```

По умолчанию `--request-id` и `--response-kind` равны `catalog`. Указанные
значения трактуются как имена enum members и должны быть canonical lowercase
Python identifiers. Соответствующие members необходимо объявить до генерации
supplier package; scaffold не изменяет vocabulary modules автоматически.

`--own-module` импортируется во время generation. Его `OwnKey` является
каноническим списком target fields: без дополнительных catalog files scaffold
создаёт для каждого member явный `TODO` mapping, который поднимает
`NotImplementedError` до ручной реализации. Сам own module не изменяется и
должен быть import-safe.

Paired catalogs используются только в необязательном режиме прямого mapping
inference:

```powershell
--join SupplierCode=OwnCode `
--own-input path\to\mapped-own.json `
--own-product-list-key prod_list
```

`--join` требует `--own-input`, а `--own-input` без `--join` является ошибкой.
`--own-product-list-key` задаёт расположение products только внутри paired
own-input и по умолчанию равен `prod_list`. Без `--join` source и target поля
показываются в готовых `schema.py`/`mapping.py`, а mapping заполняется вручную.

В paired mode tool связывает строки по явному join, после чего предлагает
direct mapping только для единственного supplier field, чьи Python values и
типы точно совпадают с own field во всех парах. Вычисляемые, нормализуемые и
неоднозначные правила остаются `TODO`.

Для нестандартной layout пути задаются явно:

```powershell
--request-ids-module my_app.contracts.request_ids `
--response-kinds-module my_app.contracts.response_kinds
```

Это требование относится к рекомендуемому application scaffold. Low-level
library contract остаётся совместимым с обычными строковыми ключами, поэтому
динамические или сторонние configs не обязаны импортировать эти enums.

### Поля request rule

| Поле | Когда требуется | Назначение |
| --- | --- | --- |
| `response_kind` | всегда | Canonical kind, объявленный приложением |
| `source` | необязательно | `http` по умолчанию или `file` |
| `method` | HTTP | HTTP method; по умолчанию `GET`, регистр нормализуется |
| `url` | HTTP | URL; для file временно принимается как alias `path` |
| `path` | file | `str` или `pathlib.Path`, допускает placeholders |
| `response_format` | необязательно | decoder; по умолчанию `json` |
| `params` | HTTP | query parameters |
| `data` | HTTP | form/text/bytes body, передаваемый как `data=` |
| `json` | HTTP | JSON-compatible body, передаваемый как `json=` |
| `headers` | HTTP | HTTP headers |
| `base_path` | file | база для относительного `path` |
| `open_options` | file | аргументы `Path.open()`: `encoding`, `errors`, `newline` |
| `reader_options` | decoder | аргументы JSON, XML или CSV decoder |
| `load_options` | XLSX | аргументы `openpyxl.load_workbook()` |
| `sheet_name` | XLSX | имя листа или его нулевой индекс |
| `header_row` | `xlsx_dict` | номер строки заголовка, начиная с 1 |
| `skip_blank_rows` | XLSX | пропускать полностью пустые строки; default `True` |
| `required_variables` | необязательно | обязательные непустые runtime variables |
| `prepare_variables` | необязательно | функция вычисления динамических значений |
| `timeout` | HTTP | timeout в секундах; default engine — 120 |

Сейчас engine намеренно поддерживает только `params`, `data`, `json` и
`headers` из keyword arguments `requests.request()`. Новые transport options
следует сначала явно добавить в общий контракт, а не молча помещать в config.

### Простой HTTP-запрос

```python
REQUESTS = {
    "supplier_price": {
        "response_kind": "catalog",
        "source": "http",
        "method": "GET",
        "url": "https://supplier.example/api/catalog",
        "response_format": "json",
        "params": {
            "login": "{supplier_login}",
            "token": "{supplier_token}",
        },
        "headers": {"Accept": "application/json"},
        "required_variables": (
            "supplier_login",
            "supplier_token",
        ),
        "timeout": 120,
    },
}
```

Placeholders рекурсивно заменяются в строках всего правила: URL, path,
options, headers и request bodies. Отсутствующий placeholder приводит к
`SupplierRequestError`, поэтому внешние значения обычно перечисляются в
`required_variables`.

Секреты не должны храниться в `transport.py`. Их передаёт приложение:

```python
data = fetch_response(
    "supplier_price",
    supplier_config,
    variables={
        "supplier_login": "...",
        "supplier_token": "...",
    },
)
```

Тем же механизмом application может вынести endpoint URL в private runtime
configuration:

```python
"url": "{supplier_catalog_url}",
"required_variables": (
    "supplier_catalog_url",
    "supplier_token",
),
```

Для CatLAV URL, credential и остальные placeholders являются одинаковыми
runtime variables. Решение считать публичный supplier endpoint приватным
принадлежит приложению.

Используйте либо `data`, либо `json` для одного request body.

## Вычисляемые значения

`prepare_variables` нужен, когда запрос требует timestamp, signature,
warehouse-зависимое значение или другой результат вычисления:

```python
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Mapping

if TYPE_CHECKING:
    from catlav import RequestContext, RequestRule


def prepare_catalog_variables(context: RequestContext) -> Mapping[str, Any]:
    token = str(context.variables["supplier_token"])
    warehouse = context.warehouse or "MAIN"
    return {
        "warehouse": warehouse,
        "signature": make_signature(token, context.now),
    }


REQUESTS: dict[str, RequestRule] = {
    "catalog_post": {
        "response_kind": "catalog",
        "method": "POST",
        "url": "https://supplier.example/api/catalog",
        "response_format": "xml",
        "data": (
            "<request>"
            "<warehouse>{warehouse}</warehouse>"
            "<signature>{signature}</signature>"
            "</request>"
        ),
        "headers": {"Content-Type": "application/xml; charset=utf-8"},
        "required_variables": ("supplier_token",),
        "prepare_variables": prepare_catalog_variables,
        "timeout": 120,
    },
}
```

Engine создаёт `RequestContext` непосредственно перед разрешением request
rule. Контекст является контейнером runtime-значений, а не загрузчиком
credentials или command-line options:

| Атрибут | Источник |
| --- | --- |
| `variables` | mapping из аргумента `variables=` |
| `warehouse` | необязательный аргумент `warehouse=` |
| `now` | необязательный `now=`, полезный для детерминированных тестов |
| `base_path` | необязательная база относительных file sources |

Сначала проверяются required runtime variables, затем вызывается
`prepare_variables`. Функция обязана вернуть mapping; её значения объединяются
с runtime variables и становятся доступны placeholders.

Обычные данные следует оставлять декларативно в `REQUESTS`. Функция нужна
только для действительно вычисляемых значений.

## Форматы ответа

HTTP и file sources используют одинаковые `response_format`:

| Формат | Результат |
| --- | --- |
| `text` (`txt`) | `str` |
| `bytes` (`bin`) | `bytes` |
| `json` | JSON-compatible Python objects |
| `xml` | структуры `dict`/`list` от `xmltodict` |
| `csv_list` | `list[list[str]]` от `csv.reader` |
| `csv_dict` | `list[dict[str, str]]` от `csv.DictReader` |
| `xlsx_list` (`xlsx`) | строки листа как `list[list[Any]]` |
| `xlsx_dict` | строки как dictionaries, ключи берутся из `header_row` |

`csv_dict` и `xlsx_dict` обычно удобнее для product mapping, поскольку
descriptor ожидает source records в виде dictionaries. List-варианты полезны
для групп и собственного preprocessing.

XLSX является optional dependency:

```powershell
python -m pip install -e ".[xlsx]"
```

По умолчанию `openpyxl.load_workbook()` получает `data_only=True` и
`read_only=True`. `data_only=True` читает сохранённые значения формул, но не
вычисляет их.

## File sources

JSON или XML:

```python
from pathlib import Path

REQUESTS = {
    "catalog_json_file": {
        "response_kind": "catalog",
        "source": "file",
        "path": Path("catalogs/supplier.json"),
        "response_format": "json",
        "open_options": {"encoding": "utf-8"},
    },
}
```

CSV dictionaries:

```python
REQUESTS = {
    "catalog_csv_file": {
        "response_kind": "catalog",
        "source": "file",
        "path": "{catalog_dir}/supplier.csv",
        "response_format": "csv_dict",
        "required_variables": ("catalog_dir",),
        "open_options": {
            "encoding": "utf-8-sig",
            "newline": "",
        },
        "reader_options": {"delimiter": ";"},
    },
}
```

Excel dictionaries:

```python
REQUESTS = {
    "catalog_xlsx_file": {
        "response_kind": "catalog",
        "source": "file",
        "path": "{catalog_dir}/supplier.xlsx",
        "response_format": "xlsx_dict",
        "required_variables": ("catalog_dir",),
        "sheet_name": "Price",
        "header_row": 2,
        "load_options": {
            "data_only": True,
            "read_only": True,
        },
    },
}
```

Относительный `path` разрешается в таком порядке:

1. runtime-аргумент `base_path=`;
2. `base_path` из request rule;
3. текущий working directory.

```python
products = fetch_and_map_response(
    "catalog",
    supplier_config,
    base_path=Path("D:/catalogs"),
)
```

Ошибки открытия файла, decoding, отсутствующего worksheet и некорректного
header оборачиваются в `SupplierRequestError` с supplier/request context.

## Parser и mapping

В CatLAV 0.2 все field mappings имеют контракт `(record, context)`.
Подготовленные справочники передаются отдельным `context=`; автоматической
загрузки ресурсов нет. Правила владения контекстом и миграция старых функций
описаны в [каноническом mapping contract](../SUPPLIER_CONFIG.md#mapping-context).

Parser и mapping адресуются по `response_kind`, но существуют независимо от
request IDs:

```python
from application.catalog_config.response_kinds import ResponseKind


supplier_config = {
    "name": SUPPLIER_NAME,
    "parsers": {
        ResponseKind.catalog: {
            "kind": "items",
            "path": "$.products[*]",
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

Для IDE библиотека экспортирует `MappingRule`. Config может объявить
`MAPPINGS: dict[ResponseKind, MappingRule]`, а затем поместить его в
`supplier_config["mappings"]`. Сам `ResponseKind` импортируется из application,
не из `catlav`.

Request без parser остаётся transport-only. Parser без mapping позволяет
получить нормализованные supplier records. Mapping требует parser того же
kind. Один parser implementation, например `"items"`, может использоваться и
для `catalog`, и для `extended`.

## Выполнение HTTP и decoding

`fetch_response()`:

1. находит `supplier_config["requests"][request_id]`;
2. проверяет `required_variables`;
3. вызывает `prepare_variables`, если он настроен;
4. заменяет placeholders;
5. передаёт правило HTTP- или file-loader;
6. читает тело;
7. декодирует его согласно `response_format`.

Transport, HTTP status, file I/O и decoding failures оборачиваются в
`SupplierRequestError`. Supplier error внутри успешного JSON/XML описывается
верхнеуровневой секцией `error` и проверяется parsing API либо явным
`validate_response()`.

Runtime `timeout=` переопределяет config. Через `client=` можно передать
requests-compatible synchronous client или `requests.Session`:

```python
import requests

with requests.Session() as session:
    data = fetch_response(
        "catalog",
        supplier_config,
        variables=secrets,
        client=session,
    )
```

Session полезна для connection pooling, cookies, proxies и общей TLS policy.
Требуемый минимальный client contract зафиксирован fake-client tests; CatLAV
не требует конкретный класс, если объект синхронно поддерживает
requests-compatible `request(...)`.

## TLS policy

TLS policy принадлежит окружению приложения, а не supplier config. Не
добавляйте `verify=False` в transport rules.

При HTTPS inspection приложение может подключить системное certificate store
до импорта кода, выполняющего запросы:

```python
import truststore

truststore.inject_into_ssl()

from catlav import fetch_and_map_response
```

Другой вариант — передать настроенную `requests.Session` через `client=`.
Proxy, retry и certificates при этом не попадают в reusable config.

## Checklist transport rule

Перед завершением нового transport проверьте:

1. У каждого request верны `response_kind`, `source` и URL/path.
2. Credentials представлены только placeholders и перечислены в
   `required_variables`.
3. Query использует `params`, body — `data` или `json`.
4. `response_format` соответствует реальному телу.
5. Вычисляемые значения изолированы в маленьком `prepare_variables`.
6. Timeout и file encoding подходят источнику.
7. Fake-client test проверяет method, URL, params/body и headers.
8. Supplier-level error покрыт sample test, если он бывает в успешном ответе.
9. Реальный запрос отдельно проверен в целевом application environment.

Диагностическую запись и повторное использование ответа см. в
[debugging.md](debugging.md).
