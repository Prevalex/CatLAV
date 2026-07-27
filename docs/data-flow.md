# Потоки данных CatLAV

Этот документ описывает выполнение по этапам: какие данные входят в каждый
компонент, что он возвращает и где искать ошибку.

Определения терминов находятся в [glossary.md](glossary.md), краткая карта
проекта — в [../PROJECT_MAP.md](../PROJECT_MAP.md).

## Полный catalog pipeline

```mermaid
%%{init: {"themeVariables": {"fontSize": "18px"}, "flowchart": {"nodeSpacing": 35, "rankSpacing": 45}}}%%
flowchart TB
    A["Application: supplier + variables"] --> B["CatLAV facade"]
    B --> C["SupplierRegistry"]
    C --> D["supplier_config"]
    D --> E["resolve request ID"]
    E --> F["prepare request"]
    F --> G{"source"}
    G -->|http| H["HTTP client"]
    G -->|file| I["Path.open / openpyxl"]
    H --> J["decoder"]
    I --> J
    J --> K["decoded response"]
    K --> L["supplier error check"]
    L --> M["catalog parser"]
    M --> N["supplier products"]
    N --> O["source descriptor converters"]
    O --> P["to_own mapping"]
    P --> Q["own catalog"]
```

### 1. Application выбирает поставщика

Обычная точка входа:

```python
products = catlav.fetch_catalog("erc", variables=secrets)
```

`CatLAV` получает config из `SupplierRegistry` и передаёт его в
`fetch_catalog_to_own()`.

Вход:

- supplier name;
- runtime variables;
- необязательные `request_id`, `warehouse`, `timeout`, `client`, `base_path`.

Ошибка:

- неизвестный supplier → `SupplierNotFoundError`.

Код:

- `catlav/application.py`;
- `catlav/registry.py`;
- `application/settings.py`.

### 2. Выбирается catalog request

`fetch_catalog_to_own()` вызывает:

```python
resolve_request_id(supplier_config, "catalog", request_id=...)
```

Если catalog request ровно один, он выбирается автоматически. Если их
несколько, вызывающий код обязан передать `request_id`.

Инварианты:

- каждый request rule явно определяет `response_kind`;
- request ID и response kind — разные понятия;
- выбранный request ID действительно должен иметь kind `catalog`.

Ошибка конфигурации → `SupplierRequestError`.

### 3. Подготавливается request

Engine:

1. проверяет `required_variables`;
2. создаёт `RequestContext`;
3. вызывает `prepare_variables`, если она настроена;
4. объединяет вычисленные и runtime variables;
5. рекурсивно подставляет placeholders в копию request rule.

Исходная конфигурация не должна изменяться.

На этом этапе, например, MTI вычисляет timestamp, signature и warehouse ID.

Ошибки:

- отсутствующая обязательная variable;
- placeholder без значения;
- не-callable `prepare_variables`;
- функция вернула не `Mapping`.

Все они представлены как `SupplierRequestError`.

Код:

- `RequestContext`;
- `_prepare_request()`;
- `_format_request_value()`;
- supplier-specific `transport.py`.

### 4. Source loader получает данные

#### HTTP

Engine формирует только поддерживаемые request arguments:

- `params`;
- `data`;
- `json`;
- `headers`;
- `timeout`.

Если `client` не передан, используется `requests.request()`. Переданный
`requests.Session`, `DumpingClient` или fake client должен иметь совместимый
синхронный метод `request()`.

Transport, HTTP status и client errors превращаются в
`SupplierRequestError`.

#### File

Путь берётся из `path` или совместимого `url`. Относительный путь разрешается
от:

1. runtime `base_path`;
2. configured `base_path`;
3. current working directory.

File open и decode errors также превращаются в `SupplierRequestError` с
supplier/request context.

Код:

- `_load_http()`;
- `_load_file()`;
- `_resolve_file_path()`.

### 5. Decoder создаёт decoded response

Decoder выбирается по `response_format`, независимо от source:

```text
HTTP JSON ─┐
File JSON ─┴→ dict/list

HTTP XML ──┐
File XML ──┴→ xmltodict structures
```

Результат может быть `dict`, `list`, `str`, `bytes` или табличными rows.

Важное различие:

> `fetch_response()` завершает работу на decoded response и не проверяет
> supplier-level error schema.

HTTP status уже проверен, но HTTP 200 может содержать ошибку поставщика внутри
JSON/XML. Поэтому:

- parsing API проверяет её автоматически;
- transport-only data требует явного `validate_response()`.

### 6. Проверяется supplier-level error

`parse_response()` начинает с `_ensure_success_response()`.

Секция `supplier_config["error"]` может описывать:

- список сообщений;
- error flag;
- status и допустимое значение;
- message и code paths.

Обнаруженная supplier error превращается в `SupplierParseError`.

`validate_response()` выполняет только эту проверку и предназначен, в
частности, для `currency` и `extended`.

### 7. Catalog parser извлекает supplier products

Parser schema берётся только из:

```python
supplier_config["parsers"]["catalog"]
```

JSONPath выбирает одну запись, список записей или несколько совпадений. Каждая
product record должна быть словарём. Пустой результат считается несовпадением
response shape и вызывает `SupplierParseError`.

Результат:

```python
list[dict[str, Any]]  # supplier products
```

### 8. Поля приводятся к типам поставщика

`convert_products_to_own()` копирует каждый supplier product, получает
converter mapping из `source_descriptor` и применяет converters.

Инвариант:

> Входные product dictionaries не изменяются conversion pipeline.

На этом этапе строка цены может стать `float`, а supplier-specific availability
— `bool`.

### 9. Формируется own product

`to_own` mapping вычисляет каждое own field по преобразованному supplier
product. Enum-like keys результата превращаются в обычные строки.

Концептуальный пример:

```text
decoded supplier record
{"sku": "A-1", "price": "10.50"}

→ catalog parser
{"sku": "A-1", "price": "10.50"}

→ source descriptor
{"sku": "A-1", "price": 10.5}

→ to_own
{"PartNum": "A-1", "NetPrice": 10.5}
```

Названия supplier fields различаются между конфигурациями; этапы остаются
одинаковыми.

## Groups pipeline

Вход:

```python
groups = catlav.fetch_and_parse(
    "mti",
    "groups",
    variables=secrets,
)
```

Путь совпадает с catalog pipeline до decoded response, затем:

```text
decoded response
→ supplier error check
→ parsers["groups"]
→ JSONPath matches
→ configured transform
→ group rows
```

Поддерживаемые transforms:

- `split_field`;
- `fields`;
- `two_level_dict`.

Groups не проходят через `source_descriptor` и `to_own`.

## Currency и extended

Эти response kinds не имеют parser pipeline:

```python
data = catlav.fetch(
    "erc",
    "currency",
    variables=secrets,
)
validate_response(data, catlav.config("erc"))
```

Путь:

```text
request preparation
→ HTTP/file loading
→ decoding
→ вызывающий код
```

Интерпретация структуры результата остаётся ответственностью application.
Попытка передать такой kind в `fetch_and_parse_response()` или
`parse_response()` приводит к `SupplierParseError`.

## DumpingClient

При HTTP source можно обернуть обычный client:

```python
with DumpingClient(
    "dumps",
    "mti.catalog",
    secrets=variables,
) as client:
    data = fetch_response(
        "catalog",
        supplier_config,
        variables=variables,
        client=client,
    )
```

Поток:

```text
prepared request
→ .rq.json
→ underlying HTTP client
→ .dmp + .response.json
→ CatLAV decoder
→ DumpingClient.record_decoded()
→ .decoded.json/.txt/.bin
```

Raw response сохраняется до `raise_for_status()`, поэтому `.dmp` остаётся даже
при HTTP error. Decoded file появляется только после успешного декодирования.

Маскирование применяется к файлам, но не изменяет объект, который
`fetch_response()` возвращает приложению.

## Offline replay

Decoded dump подключается новым transport rule:

```python
REQUESTS = {
    "catalog": {
        "response_kind": "catalog",
        "source": "file",
        "path": "dumps/mti.catalog.decoded.json",
        "response_format": "json",
    },
}
```

При этом сохраняются прежние:

- `error`;
- `parsers`;
- `source_descriptor`;
- `to_own`.

Путь после чтения файла полностью совпадает с online pipeline:

```text
decoded dump
→ supplier error check
→ catalog parser
→ source descriptor
→ to_own
→ own catalog
```

Если используется raw `.dmp`, указывается исходный response format, например
`xml`.

## Карта ошибок

| Этап | Исключение | Начать проверку |
| --- | --- | --- |
| Supplier lookup | `SupplierNotFoundError` | `application/settings.py`, registry contents |
| Request config и variables | `SupplierRequestError` | `transport.py`, `required_variables`, placeholders |
| HTTP/file I/O | `SupplierRequestError` | URL/path, timeout, credentials, network, encoding |
| JSON/XML/CSV/XLSX decoding | `SupplierRequestError` | Raw body или `.dmp`, `response_format` |
| Supplier сообщает ошибку | `SupplierParseError` | Decoded response и config section `error` |
| Response shape не совпал | `SupplierParseError` | Decoded response, JSONPath и parser transform |
| Conversion | Обычно converter exception | `schema.py`, `mapping.py`, конкретный supplier product |

## Инварианты pipeline

1. Library не знает имён поставщиков и не читает application `.env`.
2. Каждый request rule явно определяет `response_kind`.
3. Source и response format независимы.
4. Parser schema выбирается по response kind, а не по request ID.
5. `catalog` и `groups` — единственные parsable response kinds.
6. Supplier products копируются перед преобразованием типов.
7. Own schema и supplier mappings принадлежат application.
8. Реальный HTTP не нужен для parsing, conversion и offline replay tests.
