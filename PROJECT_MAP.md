# Карта проекта CatLAV

Этот файл — краткий навигатор по проекту. Он отвечает на вопрос «где искать
нужную логику». Тематические руководства перечислены в
[индексе документации](docs/index.md).

## Назначение

CatLAV загружает данные поставщиков из HTTP или файлов, декодирует ответы,
извлекает каталоги и таксономии категорий и преобразует товары разных
поставщиков в единое прикладное представление `own`.

Проект следует подходу Local As View: структура данных каждого поставщика и
правила преобразования описываются конфигурацией, а общий движок не содержит
ветвлений по именам поставщиков.

## Текущая граница

```text
application
    │ выбирает поставщиков, хранит их конфигурации и own-схему
    ▼
catlav
    общий загрузчик, decoder, parser, conversion pipeline и registry

catlav_scaffold
    отдельный authoring CLI; создаёт application-owned заготовки до runtime
```

- `catlav/` — устанавливаемая библиотека. Она не импортирует `application` и
  не знает поставщиков ASB, ERC, MTI и MUK.
- `catlav_scaffold/` — устанавливаемая вместе с библиотекой authoring-утилита.
  Она не экспортируется из `catlav` и импортирует только явно указанный
  application module для чтения `OwnKey`.
- `application/` — временное приложение. Оно владеет конфигурациями четырёх
  поставщиков, request/response vocabularies, секретами окружения и целевой
  схемой `OwnKey`.
- `application/` не входит в пакет, устанавливаемый через `pip`.

Подробные правила зависимости находятся в
[ARCHITECTURE.md](ARCHITECTURE.md).

## Основные сценарии

### Получить own-каталог

```python
from application.catalog_config.request_ids import RequestId
from application.runtime import catlav

products = catlav.fetch_and_map(
    "erc",
    RequestId.catalog,
    variables={
        "erc_email": "...",
        "erc_pass": "...",
        "erc_catalog_url": "...",
    },
)
```

Полный путь:

```text
supplier config
→ подготовленный HTTP/file request
→ decoded response
→ supplier product dictionaries
→ типизированные supplier products
→ own product dictionaries
```

`own product` на этом этапе — базовая запись приложения, а не обязательно
полностью обогащённый товар. Generic mapping не рассчитывает `UahPrice`, не
подставляет application warehouse/source index и не заменяет supplier
placeholders в URL или предварительные названия групп. Точные значения полей и
слоты последующего enrichment описаны рядом с `OwnKey` в
[`application/catalog_config/schema.py`](application/catalog_config/schema.py).

### Выбрать глубину обработки любого ответа

- `catlav.fetch_and_parse(supplier, "groups", ...)` возвращает строки
  таксономии категорий.
- `catlav.fetch(supplier, request_id, ...)` возвращает decoded response для
  любого `response_kind`.
- `catlav.fetch_and_parse(...)` требует parser для kind выбранного request.
- `catlav.fetch_and_map(...)` требует parser и mapping для этого kind.
- Kind без parser остаётся transport-only; supplier-level error для него можно
  проверить явным `validate_response()`.

Второй аргумент fetch-методов — `request_id`, а не `response_kind`.
Application свободно и независимо именует конкретные запросы и семантические
виды ответов: например, request `currency` может иметь kind `rate`, а
`daily_price` и `warehouse_stock` — общий kind `catalog`. Совпадение имён
request ID и response kind является только соглашением конкретной
конфигурации.

### Воспроизвести сохранённый ответ

`DumpingClient` может сохранить raw-ответ и decoded-результат. Затем тот же
pipeline запускается без сети с `source="file"`. Это основной способ
воспроизводить нестабильные ответы поставщиков при отладке.

Сквозное описание всех сценариев:
[docs/data-flow.md](docs/data-flow.md).

## Карта каталогов

| Путь | Ответственность |
| --- | --- |
| `catlav/` | Публичная библиотека и общий data-driven pipeline |
| `catlav/engine.py` | Подготовка запросов, HTTP/file loading, decoding, parsing и conversion |
| `catlav/application.py` | Фасад `CatLAV` и декларативные настройки приложения |
| `catlav/registry.py` | Регистрация и обнаружение supplier configs |
| `catlav/schema.py` | `FieldSpec` и `ProductDescriptor` |
| `catlav/dumping.py` | Диагностическая запись request/raw/decoded и offline replay |
| `catlav_scaffold/` | Устанавливаемый `catlav-scaffold`: генерация own schema и supplier package; paired catalogs опциональны для mapping inference |
| `application/runtime.py` | Runtime composition: создание facade из declarative settings |
| `application/catalog_config/schema.py` | Application-owned own-схема и presentation metadata |
| `application/catalog_config/request_ids.py` | Application-owned transport request vocabulary |
| `application/catalog_config/response_kinds.py` | Application-owned semantic response vocabulary |
| `application/catalog_config/settings.py` | Декларативный выбор config packages без создания facade |
| `application/catalog_config/suppliers/` | Конфигурации ASB, ERC, MTI и MUK |
| `application/samples/` | Реальные сокращённые ответы для локальных проверок |
| `application/smoke_test.py` | Локальная проверка parsing, conversion и fake HTTP |
| `application/web_smoke_test.py` | Последовательные реальные запросы к поставщикам |
| `tests/` | Контракты API/docstring, facade, file sources, dumps и examples |
| `examples/` | Исполняемые offline-сценарии public API |
| `SUPPLIER_CONFIG.md` | Самостоятельное англоязычное руководство для авторов own- и supplier-конфигураций |
| `docs/decisions/` | ADR: мотивы и последствия устойчивых решений |
| `docs/code-tours/` | Маршруты по runtime-коду основных сценариев |
| `tools/config_scaffold.py` | Тонкая source-tree compatibility wrapper для `catlav_scaffold.cli` |
| `proposals/` | Материалы и старые предложения, не участвующие в runtime |

## Конфигурация поставщика

Один пакет поставщика обычно состоит из:

```text
application/catalog_config/suppliers/<supplier>/
├── __init__.py    # собирает supplier_config
├── transport.py   # откуда и как получить данные
├── schema.py      # поля поставщика и их преобразование типов
├── mapping.py     # supplier product → own product
└── helpers.py     # необязательная supplier-specific логика
```

Главная структура — `supplier_config`:

```python
from application.catalog_config.response_kinds import ResponseKind


supplier_config = {
    "name": SUPPLIER_NAME,
    "error": {...},
    "parsers": {
        ResponseKind.catalog: {...},
        ResponseKind.groups: {...},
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

Точные значения терминов собраны в
[docs/glossary.md](docs/glossary.md).

## Публичные точки входа

Прикладной уровень:

- `CatLAV.fetch()` — загрузить и декодировать любой запрос;
- `CatLAV.fetch_and_parse()` — загрузить и применить настроенный parser;
- `CatLAV.fetch_and_map()` — загрузить, разобрать и применить mapping;
- `CatLAV.parse()` и `CatLAV.parse_and_map()` — работать с уже загруженными
  данными.

Низкоуровневый уровень:

- `fetch_response()`;
- `fetch_and_parse_response()`;
- `fetch_and_map_response()`;
- `parse_response()`;
- `parse_and_map_response()`;
- `map_records()`;
- `validate_response()`.

Регистрация и диагностика:

- `CatLAVSettings`;
- `SupplierRegistry`;
- `DumpingClient`.

Authoring CLI находится вне runtime API:

- `catlav-scaffold own` — начальная own schema из sample;
- `catlav-scaffold supplier` — supplier package по готовой own schema;
- `python -m catlav_scaffold` — эквивалентный module entry point.

Экспортируемый API перечислен в [catlav/__init__.py](catlav/__init__.py).

## Где находится логика

- Общие правила выполнения и обработки ошибок — `catlav/engine.py`.
- URL, HTTP method, file path, credentials placeholders и response format —
  `transport.py` конкретного поставщика.
- JSONPath и parsing transforms — `supplier_config["parsers"][response_kind]`.
- Descriptor и field mapping — `supplier_config["mappings"][response_kind]`.
- Приведение полей поставщика к Python-типам — `schema.py`.
- Бизнес-правила формирования own-полей — `mapping.py` и `helpers.py`.
- Состав целевой own-схемы — `application/catalog_config/schema.py`.
- Заполнение application enrichment fields после base mapping не входит в
  текущий pipeline CatLAV.
- Чтение `.env` и выбор поставщиков — ответственность приложения, не
  библиотеки.
- Объявление допустимых response kinds —
  `application/catalog_config/response_kinds.py`; registry проверяет их при регистрации.
- Имена конкретных запросов объявляет текущее application в
  `application/catalog_config/request_ids.py`; supplier configs используют их
  как ключи `supplier_config["requests"]`. Они не входят в response vocabulary
  и не обязаны совпадать с response kinds.

## Состояние и побочные эффекты

CatLAV не имеет базы данных и не хранит состояние между запусками.

- `SupplierRegistry` хранит зарегистрированные конфигурации только в памяти.
- HTTP loader выполняет синхронные сетевые запросы.
- File loader только читает настроенные файлы.
- `DumpingClient` записывает диагностические файлы в явно переданный каталог.
- Секреты передаются через `variables`; библиотека не читает `.env`.

## Установка и проверки

```powershell
python -m pip install -e .
python -m application
python -m application.smoke_test
python -m pytest
python -m mypy catlav catlav_scaffold application\catalog_config\request_ids.py application\catalog_config\response_kinds.py application\catalog_config\settings.py application\runtime.py examples tests\test_file_sources.py tests\test_dumping_client.py tests\test_examples.py tests\test_documented_contracts.py --ignore-missing-imports --explicit-package-bases
```

Реальные запросы выполняются отдельно и могут быть долгими:

```powershell
python -m application.web_smoke_test
python -m application.web_smoke_test --only mti.groups
```

Не запускайте web smoke test как обычную локальную проверку без явной
необходимости.

## Текущие ограничения

- HTTP API синхронный.
- Количество и имена response kinds определяет application.
- Любой declared kind может иметь parser и mapping; наличие стадий определяется
  supplier config.
- XLSX требует optional dependency `openpyxl`.
- Резервирование, счета, отгрузка и другие транзакционные операции пока не
  входят в задачу библиотеки.
- `application/` остаётся в репозитории временно, пока стабилизируется API.

## Что читать

Для первого знакомства:

1. Этот файл.
2. [docs/glossary.md](docs/glossary.md).
3. [docs/data-flow.md](docs/data-flow.md).
4. [catlav/application.py](catlav/application.py).
5. Публичные функции в [catlav/engine.py](catlav/engine.py).
6. Один пакет поставщика, например
   [application/catalog_config/suppliers/mti/](application/catalog_config/suppliers/mti/).
7. Контрактные тесты в
   [tests/test_application_contract.py](tests/test_application_contract.py).
8. [Code tours](docs/code-tours/README.md) и один
   [исполняемый example](examples/README.md).

Практические руководства:

- [полный путь от установки до собственной supplier configuration](SUPPLIER_CONFIG.md);
- [transport, parser и mapping configuration](docs/configuration.md);
- [настройка приложения и регистрация](docs/application-setup.md);
- [добавление поставщика](docs/adding-supplier.md);
- [diagnostic dumps и offline replay](docs/debugging.md);
- [архитектурные решения](docs/decisions/README.md).
