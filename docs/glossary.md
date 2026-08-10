# Словарь CatLAV

Этот словарь фиксирует значения терминов именно в CatLAV. Кодовые имена
оставлены на английском, чтобы их можно было напрямую искать в проекте.

## Library

Устанавливаемый пакет `catlav`. Содержит общий pipeline, registry, схемы и
диагностический клиент. Не содержит конфигураций конкретных поставщиков и не
читает `.env`.

Не путать с временным `application`, который использует библиотеку.

## Application

Код, который выбирает supplier configs, получает секреты и определяет целевой
формат данных. В этом репозитории это каталог `application/`.

Именно application владеет конфигурациями ASB, ERC, MTI, MUK, схемой
`OwnKey` и vocabularies `RequestId`/`ResponseKind`. Каталог временный и не
устанавливается вместе с библиотекой.

## Supplier

Внешний источник товарных данных. В текущем application зарегистрированы
`asb`, `erc`, `mti`, `muk`.

Supplier name — нормализованное имя конфигурации, например `"mti"`. Оно
используется `SupplierRegistry` и фасадом `CatLAV`, но общий engine не содержит
логики вида `if supplier == "mti"`.

## Supplier configuration

Mapping, полностью описывающий интеграцию с одним поставщиком. Экспортируется
из supplier package под именем `supplier_config`.

Основные секции:

- `name` — имя поставщика;
- `requests` — способы получения данных;
- `error` — как распознать ошибку внутри decoded response;
- `parsers` — как извлечь records для конкретного `response_kind`;
- `mappings` — как привести и отобразить parsed records для конкретного
  `response_kind`.

Собирается в `application/catalog_config/suppliers/<supplier>/__init__.py`.

## Request rule

Одна запись в `supplier_config["requests"]`. Описывает источник, endpoint или
path, метод, формат ответа, шаблоны параметров, необходимые runtime variables
и timeout.

Пример:

```python
from application.catalog_config.request_ids import RequestId
from application.catalog_config.response_kinds import ResponseKind


REQUESTS = {
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "GET",
        "url": "https://supplier.example/catalog",
        "response_format": "json",
    },
}
```

## Request ID

Ключ request rule внутри `supplier_config["requests"]`, например `"catalog"`
или `"daily_price"`.

Это имя конкретного способа получения данных: endpoint, файла, варианта
параметров или другого transport rule. Текущее application заранее объявляет
допустимые имена в собственном `RequestId`, а каждый supplier config использует
нужное подмножество. Generic library продолжает принимать строки и не хранит
этот vocabulary. Request ID не задаёт семантику ответа и не обязан входить в
`ResponseKind`.

Если в обсуждении используется неформальное выражение «тип запроса», в
контрактах CatLAV ему соответствует `request_id` либо сам request rule.
Отдельного `RequestKind`, связанного с `ResponseKind`, библиотека не вводит.
Application-owned `RequestId` дисциплинирует имена, но не связывает их с kinds.

## Response kind

Обязательное семантическое назначение ответа. Количество и имена kinds
определяет application в собственном `StrEnum` и передаёт через
`CatLAVSettings.response_kinds`.

Текущее приложение объявляет:

- `catalog` — товары;
- `groups` — таксономия категорий;
- `rate` — курсы валют;
- `extended` — сопутствующие данные.

Kind сам по себе не выбирает алгоритм engine. Для любого declared kind
supplier config может определить parser и mapping. Если parser отсутствует,
kind остаётся transport-only, а вызывающий код может отдельно использовать
`validate_response()`.

Registry проверяет request/parser/mapping kinds при регистрации. Прямой
low-level engine call проверяет только то, что имя является непустой строкой.

Не путать с `response_format`: kind отвечает на вопрос «что это за данные»,
format — «как они закодированы».

## Request ID и response kind

Это два независимых пространства имён, которыми владеет application:

| Координата | Что именует | Где объявляется |
| --- | --- | --- |
| `request_id` | Конкретный transport rule: откуда и как получить данные | Application `RequestId` и ключ в `supplier_config["requests"]` |
| `response_kind` | Семантический вид decoded результата | Application vocabulary и поле request rule |

Один request rule всегда указывает ровно один `response_kind`. При этом:

- `daily_price` и `warehouse_stock` могут оба возвращать kind `catalog`;
- request ID `currency` может возвращать kind `rate`;
- `catalog → catalog` допустимо, но совпадение не имеет специального смысла;
- parser и mapping выбираются только по `response_kind`, transport — только по
  `request_id`.

CatLAV никогда не вычисляет одно имя из другого. Если несколько requests имеют
один kind, вызывающий код передаёт нужный `request_id` явно либо
`resolve_request_id()` требует однозначного соответствия.

## Source

Место, из которого loader получает данные:

- `http` — синхронный HTTP request;
- `file` — чтение локального файла.

Source не определяет формат. Например, JSON может быть получен и через HTTP, и
из файла.

## Response format

Способ преобразования HTTP body или содержимого файла в Python value.

Поддерживаются `json`, `xml`, `text`, `bytes`, `csv_dict`, `csv_list`,
`xlsx_dict`, `xlsx_list` и документированные aliases.

После этого этапа данные называются decoded response.

## Runtime variables

Значения, которые application передаёт через `variables=` во время вызова:
credentials, session IDs, API keys и другие внешние параметры.

Они подставляются в строки request rule. Сама библиотека их не хранит и не
загружает из `.env`.

## Request context

Объект `RequestContext`, передаваемый функции `prepare_variables`. Содержит:

- `variables`;
- необязательный `warehouse`;
- необязательный `now`;
- необязательный `base_path`.

Используется только для значений, которые действительно требуется вычислить
при выполнении запроса, например MTI timestamp и signature.

## Raw response

Тело HTTP-ответа до декодирования CatLAV. `DumpingClient` сохраняет его в файл
`<prefix>.dmp`.

При `mask=True` текстовое содержимое дампа может быть очищено от известных
секретов, поэтому точный побайтовый снимок требует `mask=False`.

## Decoded response

Python value после применения `response_format`, но до supplier parser и
conversion:

- JSON/XML обычно становятся `dict`/`list`;
- text становится `str`;
- bytes остаётся `bytes`;
- CSV становится списками строк или словарей строк;
- XLSX становится списками строк или словарей со значениями ячеек.

Важно: `fetch_response()` возвращает decoded response, но не вызывает
supplier-level error schema. Такая проверка происходит в `parse_response()` или
явно через `validate_response()`.

## Error schema

Секция `supplier_config["error"]`, которая описывает, как найти status, flag,
message или code внутри decoded response.

Она нужна, когда сервер вернул HTTP success, но сообщил об ошибке в JSON/XML.
Такая ошибка превращается в `SupplierParseError`.

## Parser schema

Запись `supplier_config["parsers"][response_kind]`, описывающая извлечение
supplier records из decoded response.

- Parser kind `items` использует JSONPath и возвращает словари records.
- Parser kind `groups` дополнительно применяет один из настроенных transforms
  и возвращает group rows.

Parser schema не адресуется через request ID и не выбирается ветвлением engine
по имени `response_kind`.

## Supplier product

Словарь одного товара в терминах поставщика, извлечённый catalog parser.

До conversion названия и типы полей принадлежат поставщику. Например, цена
может ещё быть строкой, а наличие — supplier-specific значением.

## Group row

Нормализованная строка таксономии категорий, возвращённая groups parser.
Форма зависит от transform и может содержать путь идентификаторов и имя
категории.

Текущие group configs не определяют mapping; их конечным результатом остаются
group rows.

## FieldSpec

Декларативное описание одного поля: key, ожидаемый тип, converter, format и
дополнительные метаданные.

Определён в `catlav/schema.py`. Набор `FieldSpec` образует
`ProductDescriptor`.

## Source descriptor

`ProductDescriptor` внутри одного
`supplier_config["mappings"][response_kind]`. Предоставляет mapping field key →
converter.

Во время conversion применяется к копиям supplier products; исходные словари
не должны изменяться.

## Mapping rule

Запись `supplier_config["mappings"][response_kind]`, содержащая:

- `source_descriptor` — converters исходных полей;
- `mapping` — target keys и функции, вычисляющие их значения по одному
  преобразованному record.

Mapping rule применяется только после parser schema для того же
`response_kind`. Конкретные field mappings находятся в
`application/catalog_config/suppliers/<supplier>/mapping.py`, а не в общем engine.

## Own product

Словарь товара в едином формате application. Ключи результата преобразуются в
обычные строки, например `"PartNum"`, `"NetPrice"`, `"GroupID"`.

Состав own-схемы определён `OwnKey` в
`application/catalog_config/schema.py`. Он принадлежит application, а не
универсальному контракту библиотеки.

## Own catalog

Список own products, возвращаемый generic mapping pipeline для настроенного
catalog request.

Это конечный результат catalog pipeline.

## Supplier registry

`SupplierRegistry` — in-memory mapping supplier name → supplier config.

Он может зарегистрировать config явно, импортировать один модуль или обнаружить
непосредственные подпакеты configuration package. Повторяющиеся имена
запрещены. Registry также хранит application response vocabulary и проверяет
все kinds supplier config до выполнения запросов.

## CatLAV facade

Класс `CatLAV`, связывающий registry с high-level методами по имени
поставщика: `fetch`, `fetch_and_parse`, `fetch_and_map`, `parse`,
`parse_and_map`.

Фасад не добавляет supplier-specific поведение; он делегирует общему engine.

## DumpingClient

Синхронная client wrapper для диагностики HTTP. Сохраняет:

- подготовленный и фактически отправленный request;
- raw response;
- response metadata;
- decoded response.

Если underlying client не передан, создаёт собственный `requests.Session`.
Маскирование влияет только на записываемые файлы, а не на значение,
возвращаемое CatLAV.

## Offline replay

Повторное выполнение parsing/conversion без обращения к сайту поставщика.

Сохранённый `.decoded.json` подключается как `source="file"` и
`response_format="json"`. Raw `.dmp` также можно использовать как file source с
исходным response format, например `xml`.
