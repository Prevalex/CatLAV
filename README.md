# CatLAV: Catalogs via Local As View

CatLAV — устанавливаемая Python-библиотека для data-driven загрузки,
разбора и преобразования каталогов поставщиков по подходу Local As View.
Supplier-specific transport, schema и mapping описываются конфигурацией;
общий engine не содержит ветвлений по именам поставщиков.

В репозитории находятся намеренно разделённые runtime и authoring слои:

- `catlav/` — библиотека, устанавливаемая через `pip`;
- `catlav_scaffold/` — устанавливаемая CLI-утилита для создания начальных
  application-owned конфигураций;
- `application/` — временное приложение с own-схемой и конфигурациями ASB,
  ERC, MTI и MUK.

`application/` не входит в устанавливаемый пакет. `catlav_scaffold` также не
входит в runtime API `catlav` и загружает application module только по явно
переданному `--own-module`.

## Установка

Из package index:

```powershell
python -m pip install catlav
```

Editable install для разработки:

```powershell
python -m pip install -e .
```

С optional XLSX support:

```powershell
python -m pip install -e ".[xlsx]"
```

Dev dependencies:

```powershell
python -m pip install -e ".[dev]"
```

Установка также добавляет команду для подготовки конфигураций:

```powershell
catlav-scaffold --help
```

Эквивалентный запуск через Python — `python -m catlav_scaffold`. Own schema
обычно создают один раз командой `catlav-scaffold own`, проверяют вручную,
объявляют application vocabularies и затем создают supplier packages командой
`catlav-scaffold supplier`. Полный порядок описан в
[добавлении поставщика](docs/adding-supplier.md).

Безопасная application entry point только перечисляет зарегистрированных
поставщиков:

```powershell
python -m application
```

## Первый вызов

Обычно прикладной код использует настроенный facade:

```python
from application.catalog_config.request_ids import RequestId
from application.runtime import catlav


secrets = {
    "erc_email": "...",
    "erc_pass": "...",
    "erc_catalog_url": "...",
}

products = catlav.fetch_and_map(
    "erc",
    RequestId.catalog,
    variables=secrets,
)
```

Доступны три уровня выполнения:

```python
raw_data = catlav.fetch("erc", RequestId.catalog, variables=secrets)
supplier_records = catlav.fetch_and_parse(
    "erc",
    RequestId.catalog,
    variables=secrets,
)
own_records = catlav.fetch_and_map(
    "erc",
    RequestId.catalog,
    variables=secrets,
)
```

- `fetch` загружает и декодирует ответ;
- `fetch_and_parse` дополнительно применяет configured parser;
- `fetch_and_map` дополнительно применяет configured mapping.

В этих fetch-методах второй аргумент — `request_id`, то есть имя конкретного
transport rule. `response_kind` — отдельное имя семантики результата; оно
используется внутри request rule и в методах обработки уже decoded data
(`parse`, `parse_and_map`).

Текущее application объявляет допустимые имена в собственном `RequestId`.
Generic library по-прежнему принимает строки и не содержит этот vocabulary.

Оба пространства имён задаёт приложение независимо. Например,
`request_id="daily_price"` может объявлять `response_kind="catalog"`, а
`request_id="currency"` — `response_kind="rate"`. Совпадение вроде
`"catalog" → "catalog"` допустимо, но CatLAV ничего из него не выводит.
Несколько request IDs могут ссылаться на один response kind.

Низкоуровневые функции принимают `supplier_config` напрямую:

```python
from application.catalog_config.request_ids import RequestId
from application.runtime import catlav
from catlav import fetch_and_map_response


config = catlav.config("erc")
products = fetch_and_map_response(
    RequestId.catalog,
    config,
    variables=secrets,
)
```

## Минимальная конфигурация

Request ID принадлежит приложению и выбирает transport rule. Обязательный,
независимо названный `response_kind` связывает ответ с необязательными parser
и mapping stages:

```python
from enum import StrEnum


class ResponseKind(StrEnum):
    catalog = "catalog"
    groups = "groups"
    extended = "extended"
    rate = "rate"


REQUESTS = {
    "daily_price": {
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

supplier_config = {
    "name": "supplier",
    "error": {...},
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

Приложение передаёт `tuple(ResponseKind)` через
`CatLAVSettings.response_kinds`. Registry проверяет request/parser/mapping
kinds при регистрации. Библиотека не содержит их фиксированного списка.
Наличие `parsers[response_kind]` и `mappings[response_kind]` определяет
доступную глубину обработки.

HTTP и file sources используют общие decoders: JSON, XML, text, bytes, CSV и
XLSX. Полный контракт, включая placeholders, `prepare_variables`, file paths,
clients и TLS policy, находится в
[docs/configuration.md](docs/configuration.md).

## Граница library/application

Библиотека:

- загружает HTTP/file sources и декодирует данные;
- выполняет configured parsing и mapping;
- предоставляет in-memory registry и application facade;
- не читает `.env`, не знает имён поставщиков, response kinds и `OwnKey`.

Приложение:

- выбирает и регистрирует supplier configs;
- объявляет собственный vocabulary response kinds;
- владеет credentials loading, own-схемой и supplier-specific rules;
- определяет TLS, proxy, retry, persistence и scheduling policy.

Подробные правила зависимости описаны в
[ARCHITECTURE.md](ARCHITECTURE.md).

## Проверки

Локальные проверки не обращаются к supplier endpoints:

```powershell
python -m application.smoke_test
python -m pytest
python -m ruff check catlav catlav_scaffold application tests tools examples --select E9,F
python -m mypy catlav catlav_scaffold application\catalog_config\request_ids.py application\catalog_config\response_kinds.py application\catalog_config\settings.py application\runtime.py examples tests\test_file_sources.py tests\test_dumping_client.py tests\test_examples.py tests\test_documented_contracts.py --ignore-missing-imports --explicit-package-bases
python -m compileall -q catlav catlav_scaffold application tests tools examples
git diff --check
```

Реальный web smoke запускается отдельно и может быть долгим:

```powershell
python -m application.web_smoke_test
python -m application.web_smoke_test --only mti.groups
```

Credentials и options web smoke описаны в
[docs/application-setup.md](docs/application-setup.md).

## Документация

Если ваша задача — установить библиотеку и с нуля описать own-каталог и своих
поставщиков, начните с англоязычного
[SUPPLIER_CONFIG.md](SUPPLIER_CONFIG.md).

Для изучения самого проекта начните с [PROJECT_MAP.md](PROJECT_MAP.md), затем
используйте [docs/index.md](docs/index.md) как индекс подробных документов:

- [термины](docs/glossary.md);
- [data flow и ошибки](docs/data-flow.md);
- [конфигурация transport/parser/mapping](docs/configuration.md);
- [настройка приложения и регистрация](docs/application-setup.md);
- [добавление поставщика](docs/adding-supplier.md);
- [диагностические dumps и offline replay](docs/debugging.md);
- [архитектурные решения и code tours](docs/index.md);
- [исполняемые offline examples](examples/README.md).

## Текущие ограничения

- HTTP API синхронный.
- Транзакционные операции — reservation, invoice, shipment — не входят в
  текущую область библиотеки.
- `application/` остаётся временно в этом репозитории до стабилизации
  library API.
