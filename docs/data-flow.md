# Потоки данных CatLAV

Этот документ описывает выполнение по этапам: какие данные входят в каждый
компонент, что он возвращает и где искать ошибку.

Определения терминов находятся в [glossary.md](glossary.md), краткая карта
проекта — в [../PROJECT_MAP.md](../PROJECT_MAP.md).

## Полный настроенный pipeline

```mermaid
%%{init: {"themeVariables": {"fontSize": "18px"}, "flowchart": {"nodeSpacing": 35, "rankSpacing": 45}}}%%
flowchart TB
    A["Application: supplier + variables"] --> B["CatLAV facade"]
    B --> C["SupplierRegistry"]
    C --> D["supplier_config"]
    D --> E["request rule by request ID"]
    E --> F["prepare request"]
    F --> G{"source"}
    G -->|http| H["HTTP client"]
    G -->|file| I["Path.open / openpyxl"]
    H --> J["decoder"]
    I --> J
    J --> K["decoded response"]
    K --> L["supplier error check"]
    L --> M["parsers[response_kind]"]
    M --> N["parsed records"]
    N --> O["source descriptor converters"]
    O --> P["mappings[response_kind]"]
    P --> Q["mapped records"]
```

### 1. Application выбирает поставщика

Обычная точка входа:

```python
products = catlav.fetch_and_map("erc", "catalog", variables=secrets)
```

`CatLAV` получает config из `SupplierRegistry` и передаёт его вместе с
`request_id` в `fetch_and_map_response()`.

Вход:

- supplier name;
- runtime variables;
- `request_id`;
- необязательные `warehouse`, `timeout`, `client`, `base_path`.

Ошибка:

- неизвестный supplier → `SupplierNotFoundError`.

Код:

- `catlav/application.py`;
- `catlav/registry.py`;
- `application/settings.py`.

### 2. Выбирается request rule и response kind

Generic API получает точный `request_id`, выбирает
`supplier_config["requests"][request_id]` и читает обязательный
`response_kind`.

`resolve_request_id()` остаётся отдельной вспомогательной функцией.
Временный `fetch_catalog_to_own()` использует её для совместимого
автоматического выбора catalog request.

Инварианты:

- каждый request rule явно определяет `response_kind`;
- request ID и response kind — разные понятия;
- response kind пока должен быть одним из `catalog`, `groups`, `currency`,
  `extended`.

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

`validate_response()` выполняет только эту проверку и полезен для любого kind,
который вызывающий код загружает без parsing stage.

### 7. Configured parser извлекает records

Parser schema берётся из:

```python
supplier_config["parsers"][response_kind]
```

Engine не выбирает parser по имени response kind. Поле `parser["kind"]`
выбирает реализацию:

- `items` — JSONPath records в форме словарей;
- `groups` — JSONPath и настроенный taxonomy transform.

Отсутствующий parser или несовпадение response shape вызывает
`SupplierParseError`.

Результат:

```python
list[Any]  # форма определяется parser kind
```

### 8. Поля приводятся к типам поставщика

Если вызывается mapping API, `map_records()` копирует каждый parsed record,
получает converter mapping из
`supplier_config["mappings"][response_kind]["source_descriptor"]` и применяет
converters.

Инвариант:

> Входные product dictionaries не изменяются conversion pipeline.

На этом этапе строка цены может стать `float`, а supplier-specific availability
— `bool`.

### 9. Формируется mapped record

`supplier_config["mappings"][response_kind]["mapping"]` вычисляет каждое
target field по преобразованному supplier record. Enum-like keys результата
превращаются в обычные строки.

Концептуальный пример:

```text
decoded supplier record
{"sku": "A-1", "price": "10.50"}

→ parsers[response_kind]
{"sku": "A-1", "price": "10.50"}

→ source descriptor
{"sku": "A-1", "price": 10.5}

→ mappings[response_kind]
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

Текущие groups configs не имеют mapping, поэтому pipeline заканчивается на
parsed group rows.

## Currency и extended

Сейчас application configs не задают для этих kinds parser или mapping:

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
Если supplier config добавит `parsers["currency"]` или
`parsers["extended"]`, generic parsing API начнёт работать без изменения
engine. При наличии соответствующего `mappings[response_kind]` доступен и
полный mapping pipeline.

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
- `mappings`.

Путь после чтения файла полностью совпадает с online pipeline:

```text
decoded dump
→ supplier error check
→ parsers[response_kind]
→ source descriptor
→ mappings[response_kind]
→ mapped records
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
| Mapping stage не настроен | `SupplierParseError` | `mappings[response_kind]` |
| Conversion | Обычно converter exception | `schema.py`, `mapping.py`, конкретный parsed record |

## Инварианты pipeline

1. Library не знает имён поставщиков и не читает application `.env`.
2. Каждый request rule явно определяет `response_kind`.
3. Source и response format независимы.
4. Parser schema выбирается по response kind, а не по request ID.
5. Response kind не выбирает алгоритм; parser kind выбирает parser
   implementation.
6. Mapping schema выбирается по response kind и требует parser для того же
   kind.
7. Parsed dictionaries копируются перед преобразованием типов.
8. Own schema и supplier mappings принадлежат application.
9. Реальный HTTP не нужен для parsing, conversion и offline replay tests.
