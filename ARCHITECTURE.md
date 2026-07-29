# Разделение CatLAV на библиотеку и приложение

## Целевая граница

```text
CatLAV/
├── catlav/                 # устанавливаемая библиотека
├── application/            # временное приложение и его конфигурации
│   ├── settings.py
│   ├── samples/
│   └── supplier_config/
│       ├── asb/
│       ├── erc/
│       ├── mti/
│       └── muk/
├── tests/
└── pyproject.toml
```

Библиотека не импортирует `application` и не знает имён поставщиков. Приложение
зависит от `catlav`, владеет целевой схемой `OwnKey`, сетевыми настройками,
mapping-функциями и четырьмя конфигурациями поставщиков.

## Декларативная настройка

Приложение указывает Python-пакеты, внутри которых лежат конфигурационные
подпакеты поставщиков:

```python
from catlav import CatLAV, CatLAVSettings

settings = CatLAVSettings(
    supplier_packages=("application.supplier_config",),
)
catlav = CatLAV(settings)
```

`supplier_packages` содержит dotted Python import names, а не абсолютные или
относительные пути файловой системы; значение выше соответствует
`import application.supplier_config`.

Регистрация синхронно выполняется внутри `CatLAV(settings)`: для каждого явно
указанного `supplier_packages` импортируются его непосредственные подпакеты и
их `supplier_config` помещаются в in-memory registry под нормализованным
`supplier_config["name"]`. `supplier_modules` вместо discovery импортирует
только перечисленные точные пути модулей. Полный порядок запуска и примеры
описаны в
[README: Application Startup And Supplier Registration](README.md#application-startup-and-supplier-registration).

После настройки приложение обращается к поставщику по имени:

```python
products = catlav.fetch_and_map(
    "erc",
    "catalog",
    variables={"erc_email": "...", "erc_pass": "..."},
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

## Правила зависимости

- `catlav/` может зависеть только от стандартной библиотеки и зависимостей из
  `pyproject.toml`.
- `catlav/` никогда не импортирует `application/`.
- `application/` может импортировать публичный API `catlav`.
- Секреты передаются приложением через `variables`; библиотека не читает `.env`.
- Новый поставщик добавляется как новый подпакет конфигураций, без ветвления в
  движке.
- Источник данных и его формат независимы: `source` выбирает HTTP или файл,
  `response_format` выбирает JSON/XML/text/bytes/CSV/XLSX decoder.
- Идентификатор запроса принадлежит приложению; семантику результата задаёт
  отдельный `response_kind`: `catalog`, `groups`, `currency` или `extended`.
- Parser-схемы находятся в `supplier_config["parsers"]` и адресуются по
  `response_kind`, а не по transport request ID.
- Mapping-схемы находятся в `supplier_config["mappings"]` и также адресуются
  по `response_kind`.
- `response_kind` не выбирает алгоритм engine: доступная глубина обработки
  определяется наличием parser и mapping для этого kind.
- Диагностическая запись HTTP не встроена в конфигурации поставщиков:
  приложение явно передаёт `DumpingClient` через аргумент `client`.

## Этапы миграции

- [x] Создать устанавливаемый пакет `catlav`.
- [x] Перенести общий движок, схемы, конвертеры и утилиты.
- [x] Перенести четыре прикладные конфигурации в `application`.
- [x] Добавить декларативную регистрацию конфигурационных пакетов.
- [x] Перевести smoke-проверки на новый публичный API.
- [x] Добавить packaging-конфигурацию и контрактные тесты.
- [ ] После стабилизации библиотеки вынести `application/` в отдельный проект.
