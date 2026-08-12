# Разделение CatLAV на библиотеку и приложение

## Целевая граница

```text
CatLAV/
├── catlav/                 # устанавливаемая библиотека
├── catlav_scaffold/        # устанавливаемый authoring CLI
├── application/            # временное приложение и его конфигурации
│   ├── runtime.py          # создаёт facade из declarative settings
│   ├── samples/
│   └── catalog_config/
│       ├── schema.py
│       ├── response_kinds.py
│       ├── settings.py
│       └── suppliers/
│           ├── asb/
│           ├── erc/
│           ├── mti/
│           └── muk/
├── tests/
└── pyproject.toml
```

Runtime-библиотека не импортирует `application` и не знает имён поставщиков.
Приложение зависит от `catlav`, владеет целевой схемой `OwnKey`, сетевыми
настройками, mapping-функциями, request/response vocabularies и четырьмя
конфигурациями поставщиков.

`catlav_scaffold` распространяется в том же distribution, но является
отдельным authoring package, а не частью runtime API `catlav`. Он может
динамически импортировать только application module, явно переданный автором
через `--own-module`, чтобы прочитать `OwnKey` и сгенерировать Python imports.
Обратной зависимости `catlav → catlav_scaffold` или `catlav → application`
нет. Решение зафиксировано в
[ADR-0008](docs/decisions/0008-distributed-scaffold-cli.md).

Причины выбора этой границы и отклонённые варианты зафиксированы в
[ADR-0001](docs/decisions/0001-library-application-boundary.md).

## Декларативная настройка

Приложение указывает Python-пакеты, внутри которых лежат конфигурационные
подпакеты поставщиков:

```python
from application.catalog_config.response_kinds import ResponseKind
from catlav import CatLAVSettings

catlav_settings = CatLAVSettings(
    response_kinds=tuple(ResponseKind),
    supplier_packages=("application.catalog_config.suppliers",),
)
```

Runtime composition остаётся в application code:

```python
from catlav import CatLAV

from application.catalog_config.settings import catlav_settings


catlav = CatLAV(catlav_settings)
```

`supplier_packages` содержит dotted Python import names, а не абсолютные или
относительные пути файловой системы; значение выше соответствует
`import application.catalog_config.suppliers`.

Регистрация синхронно выполняется внутри `CatLAV(catlav_settings)`: для каждого явно
указанного `supplier_packages` импортируются его непосредственные подпакеты и
их `supplier_config` помещаются в in-memory registry под нормализованным
`supplier_config["name"]`. `supplier_modules` вместо discovery импортирует
только перечисленные точные пути модулей. Полный порядок запуска и примеры
описаны в [настройке приложения](docs/application-setup.md).

После настройки приложение обращается к поставщику по имени:

```python
products = catlav.fetch_and_map(
    "erc",
    "catalog",
    variables={
        "erc_email": "...",
        "erc_pass": "...",
        "erc_catalog_url": "...",
    },
)
```

## Публичные уровни API

1. `CatLAV` — создаваемый приложением фасад над engine и registry. Он принимает
   имя поставщика, находит его config и делегирует операции `fetch`, `parse` и
   `map` общему движку.
2. `SupplierRegistry` — in-memory mapping `supplier name → supplier_config`.
   Он наполняется явно или через import-based discovery, нормализует имена и
   запрещает повторную регистрацию одного поставщика.
3. Функции `fetch_*`, `parse_*`, `map_records` — низкоуровневый API движка
   для прямой работы с конфигурационным mapping.
4. `FieldSpec`, `ProductDescriptor` и `catlav.converters` — строительные блоки
   конфигураций.
5. `DumpingClient` — необязательная диагностическая обёртка над синхронным
   HTTP-клиентом для записи и последующего воспроизведения ответов.

`catlav-scaffold` — отдельная command-line поверхность для authoring. Она не
является шестым уровнем runtime API и не экспортируется из `catlav.__init__`.

## Правила зависимости

- `catlav/` может зависеть только от стандартной библиотеки и зависимостей из
  `pyproject.toml`.
- `catlav/` никогда не импортирует `application/`.
- `catlav/` не импортирует `catlav_scaffold/`; установка CLI не меняет runtime
  imports и зависимости библиотеки.
- `catlav_scaffold/` импортирует application code только по явному dotted
  module name. Такой module обязан быть importable и import-safe.
- `application/` может импортировать публичный API `catlav`.
- `application/catalog_config/` содержит декларации и не импортирует
  `application/runtime.py`; создание facade принадлежит runtime composition.
- Секреты передаются приложением через `variables`; библиотека не читает `.env`.
- Новый поставщик добавляется как новый подпакет конфигураций, без ветвления в
  движке.
- Источник данных и его формат независимы: `source` выбирает HTTP или файл,
  `response_format` выбирает JSON/XML/text/bytes/CSV/XLSX decoder.
- Идентификатор запроса принадлежит приложению; семантику результата задаёт
  отдельный application-owned `response_kind`.
- Эти имена образуют независимые пространства: request IDs являются ключами
  конкретных transport rules, response kinds — ключами семантических parser и
  mapping stages. Совпадение имён допустимо, но не создаёт неявной связи.
- Допустимые kinds объявляются в
  `application/catalog_config/response_kinds.py`, передаются
  через `CatLAVSettings` и проверяются registry при startup.
- Parser-схемы находятся в `supplier_config["parsers"]` и адресуются по
  `response_kind`, а не по transport request ID.
- Mapping-схемы находятся в `supplier_config["mappings"]` и также адресуются
  по `response_kind`.
- `response_kind` не выбирает алгоритм engine: доступная глубина обработки
  определяется наличием parser и mapping для этого kind.
- Диагностическая запись HTTP не встроена в конфигурации поставщиков:
  приложение явно передаёт `DumpingClient` через аргумент `client`.

Связанные решения о request semantics, decoders и replay перечислены в
[индексе ADR](docs/decisions/README.md).

## Этапы миграции

- [x] Создать устанавливаемый пакет `catlav`.
- [x] Перенести общий движок, схемы, конвертеры и утилиты.
- [x] Перенести четыре прикладные конфигурации в `application`.
- [x] Добавить декларативную регистрацию конфигурационных пакетов.
- [x] Передать application владение response kind vocabulary.
- [x] Отделить `catalog_config` declarations от application runtime composition.
- [x] Перевести smoke-проверки на новый публичный API.
- [x] Добавить packaging-конфигурацию и контрактные тесты.
- [x] Распространять config scaffold как отдельный authoring package и console
  command без расширения runtime API.
- [ ] После стабилизации библиотеки вынести `application/` в отдельный проект.
