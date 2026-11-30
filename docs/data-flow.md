# Потоки данных CatLAV

Этот документ описывает выполнение по этапам: какие данные входят в каждый
компонент, что он возвращает и где искать ошибку.

Определения терминов находятся в [glossary.md](glossary.md), краткая карта
проекта — в [../PROJECT_MAP.md](../PROJECT_MAP.md).

Маршрут по конкретным функциям engine:
[code tour fetch → parse → map](code-tours/fetch-parse-map.md).

## Полный настроенный pipeline

```mermaid
%%{init: {"themeVariables": {"fontSize": "18px"}, "flowchart": {"nodeSpacing": 35, "rankSpacing": 45}}}%%
flowchart TB
    A["Application: supplier + variables"] --> B["CatLAV facade"]
    R["Application: declared response kinds"] --> C["SupplierRegistry"]
    B --> C
    C --> D["supplier_config"]
    D --> E["request rule by application request ID"]
    E --> F["prepare request"]
    F --> G{"source"}
    G -->|http| H["HTTP client"]
    G -->|file| I["Path.open / openpyxl"]
    H --> J["decoder"]
    I --> J
    J --> K["decoded response"]
    K --> L["supplier error check"]
    L --> M["parsers[semantic response_kind]"]
    M --> N["parsed records"]
    N --> O["source descriptor converters"]
    O --> P["mappings[response_kind]"]
    P --> Q["mapped records"]
```

### 1. Application выбирает поставщика

Обычная точка входа:

```python
products = catlav.fetch_and_map("demo", "daily_catalog", variables=secrets)
```

`CatLAV` получает config из `SupplierRegistry` и передаёт его вместе с
`request_id` в `fetch_and_map_response()`.

До первого вызова registry уже проверил request/parser/mapping kinds каждого
supplier config по vocabulary из `CatLAVSettings.response_kinds`.

Вход:

- supplier name;
- runtime variables;
- `request_id`;
- необязательные `warehouse`, `timeout`, `client`, `base_path`.

Ошибка:

- неизвестный supplier → `SupplierNotFoundError`.
- undeclared или некорректный kind при startup → `SupplierConfigError`.

Код:

- `catlav/application.py`;
- `catlav/registry.py`;
- runtime composition и catalog settings конкретного приложения.

### 2. Выбирается request rule и response kind

Generic API получает точный `request_id`, выбирает
`supplier_config["requests"][request_id]` и читает обязательный
`response_kind`.

`resolve_request_id()` остаётся отдельной вспомогательной функцией.

Инварианты:

- каждый request rule явно определяет `response_kind`;
- request ID и response kind — разные, независимо именуемые application
  координаты;
- request ID выбирает конкретный transport rule, response kind группирует
  ответы по семантике;
- несколько request IDs могут иметь один response kind, а совпадение их строк
  ничего не меняет;
- допустимые response kinds объявляет application;
- engine проверяет форму имени, registry — принадлежность vocabulary.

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

Вызывающий код передаёт ранее подготовленные справочники через `context=`.
`map_records()` создаёт отдельный `MappingContext` и передаёт его вместе с
типизированным record каждой field mapping function. Состав ресурсов защищён
от изменения; сами объекты ресурсов используются только для чтения. Контекст
не хранится в supplier config, не загружается автоматически и не уходит в HTTP.
Подробный контракт: [Mapping context](../SUPPLIER_CONFIG.md#mapping-context).

`supplier_config["mappings"][response_kind]["mapping"]` вычисляет каждое
target field по преобразованному supplier record и контексту. Enum-like keys результата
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
    RequestId.groups,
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

Если application config не задаёт mapping для taxonomy kind, pipeline
заканчивается на parsed group rows.

## Transport-only response kind

Application config может не задавать для отдельного kind parser или mapping:

```python
data = catlav.fetch(
    "demo",
    "currency",
    variables=secrets,
)
validate_response(data, catlav.config("demo"))
```

Путь:

```text
request preparation
→ HTTP/file loading
→ decoding
→ вызывающий код
```

Интерпретация структуры результата остаётся ответственностью application.
Request ID `currency` здесь может объявлять kind `rate`. Если supplier config
добавит `parsers["rate"]`, generic parsing API начнёт работать без изменения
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
    "catalog_replay": {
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

Для запуска replay вызывающий код передаёт новый request ID
`"catalog_replay"`. Parser и mapping продолжают выбираться по прежнему
response kind `"catalog"`.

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
| Supplier registration | `SupplierConfigError` | `response_kinds.py`, request/parser/mapping keys |
| Supplier lookup | `SupplierNotFoundError` | runtime composition, catalog settings, registry contents |
| Request config и variables | `SupplierRequestError` | `transport.py`, `required_variables`, placeholders |
| HTTP/file I/O | `SupplierRequestError` | URL/path, timeout, credentials, network, encoding |
| JSON/XML/CSV/XLSX decoding | `SupplierRequestError` | Raw body или `.dmp`, `response_format` |
| Supplier сообщает ошибку | `SupplierParseError` | Decoded response и config section `error` |
| Response shape не совпал | `SupplierParseError` | Decoded response, JSONPath и parser transform |
| Mapping stage не настроен | `SupplierParseError` | `mappings[response_kind]` |
| Conversion | Обычно converter exception | `schema.py`, `mapping.py`, конкретный parsed record |

## Инварианты pipeline

1. Library не знает имён поставщиков и конкретных response kinds, не читает
   application `.env`.
2. Каждый request rule явно определяет `response_kind`; request ID и
   response kind принадлежат application, именуются независимо и не выводятся
   друг из друга.
3. Registry до runtime I/O проверяет config kinds по application vocabulary.
4. Source и response format независимы.
5. Parser schema выбирается по response kind, а не по request ID.
6. Response kind не выбирает алгоритм; parser kind выбирает parser
   implementation.
7. Mapping schema выбирается по response kind и требует parser для того же
   kind.
8. Parsed dictionaries копируются перед преобразованием типов.
9. Own schema и supplier mappings принадлежат application.
10. Реальный HTTP не нужен для parsing, conversion и offline replay tests.
