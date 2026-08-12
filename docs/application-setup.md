# Настройка приложения

Этот документ описывает ответственность приложения: выбор supplier configs,
их регистрация, загрузка credentials и команды временного приложения.
Граница между приложением и библиотекой зафиксирована в
[ARCHITECTURE.md](../ARCHITECTURE.md).

Порядок вызовов в runtime-коде показан в
[code tour регистрации](code-tours/registration.md).

## Разделение configuration и runtime

Рекомендуемая структура хранит все декларации CatLAV в отдельном
application-owned package `catalog_config`, а создание facade оставляет в
runtime-коде приложения:

```text
application/
├── runtime.py
└── catalog_config/
    ├── schema.py
    ├── request_ids.py
    ├── response_kinds.py
    ├── settings.py
    └── suppliers/
        ├── __init__.py
        └── <supplier>/
```

`catalog_config/settings.py` только объявляет settings и не создаёт facade:

```python
from application.catalog_config.response_kinds import RESPONSE_KINDS
from catlav import CatLAVSettings


catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_packages=("application.catalog_config.suppliers",),
)
```

`application/runtime.py` выполняет runtime composition:

```python
from catlav import CatLAV

from application.catalog_config.settings import catlav_settings


catlav = CatLAV(catlav_settings)
```

Таким образом, импорт schema, request или response vocabulary не создаёт
registry.
Значения `supplier_packages` остаются dotted Python import names, а не путями
файловой системы.

## Application request IDs

Текущее приложение заранее объявляет имена transport requests:

```python
# application/catalog_config/request_ids.py
from enum import StrEnum


class RequestId(StrEnum):
    catalog = "catalog"
    currency = "currency"
    groups = "groups"


REQUEST_IDS: tuple[RequestId, ...] = tuple(RequestId)
```

Supplier transport config использует members enum как ключи `REQUESTS` и
реализует только нужное подмножество. Application contract test проверяет, что
в зарегистрированных configs нет строковых ключей вне этого vocabulary.

`REQUEST_IDS` не передаётся в `CatLAVSettings`: generic library адресует
request rule только по ключу и не требует общего набора от других приложений.
Наличие ID в enum также не означает, что его поддерживает каждый supplier.

`catlav-scaffold supplier` записывает import этого module в generated
transport. При стандартной layout путь выводится из соседнего own module
автоматически; для нестандартной структуры передаётся
`--request-ids-module`.

Сам `--own-module` импортируется scaffold-ом для чтения `OwnKey`. Поэтому
application config modules должны сохранять общий инвариант import safety: не
создавать facade, не загружать credentials и не выполнять supplier I/O.

## Application response kinds

Приложение один раз объявляет свой semantic vocabulary:

```python
# application/catalog_config/response_kinds.py
from enum import StrEnum


class ResponseKind(StrEnum):
    catalog = "catalog"
    groups = "groups"
    extended = "extended"
    rate = "rate"


RESPONSE_KINDS: tuple[ResponseKind, ...] = tuple(ResponseKind)
```

Enum принадлежит application и не экспортируется библиотекой. Имена должны
быть непустыми canonical lowercase strings. Один supplier реализует только
нужное ему подмножество.

Этот enum объявляет только семантические виды ответов. Имена конкретных
запросов объявляются независимо в `RequestId` и используются как ключи
`supplier_config["requests"]`. Например, `RequestId.currency` текущего
приложения имеет `ResponseKind.rate`; несколько request IDs также могут иметь
один kind. Совпадение `catalog → catalog` не является контрактом библиотеки.

`SupplierRegistry` при регистрации проверяет:

- `requests[request_id]["response_kind"]`;
- ключи `parsers`;
- ключи `mappings`.

Undeclared, пустой или неканонический kind приводит к `SupplierConfigError`
при startup, до сетевого запроса. Зарегистрированные config mappings после
этого считаются неизменяемыми.

`catlav-scaffold supplier` аналогично записывает import `ResponseKind` из
module рядом с own schema либо из явно переданного
`--response-kinds-module`. Во время generation динамически импортируется
только `--own-module`; vocabulary modules проверяются обычным Python import
при загрузке generated supplier config.

Регистрация синхронно происходит в `CatLAV(catlav_settings)`. Конструктор создаёт
in-memory `SupplierRegistry` и обрабатывает только явно перечисленные sources.
Он не сканирует весь filesystem, не обращается к поставщикам и не сохраняет
registry между запусками.

Для каждого `supplier_packages` CatLAV:

1. импортирует названный parent package;
2. перечисляет его непосредственные child packages без рекурсии;
3. импортирует каждый child package;
4. регистрирует экспортированный `supplier_config` под нормализованным
   `supplier_config["name"]`.

Временное приложение получает:

```text
application.catalog_config.suppliers.asb  → registry["asb"]
application.catalog_config.suppliers.erc  → registry["erc"]
application.catalog_config.suppliers.mti  → registry["mti"]
application.catalog_config.suppliers.muk  → registry["muk"]
```

После импорта facade готов:

```python
from application.catalog_config.request_ids import RequestId
from application.runtime import catlav

data = catlav.fetch("erc", RequestId.currency, variables=secrets)
```

## Явно перечисленные modules

`supplier_modules` импортирует только точные module paths. Каждый такой
модуль должен непосредственно экспортировать `supplier_config`:

```python
catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_modules=(
        "my_application.erc_config",
        "my_application.mti_config",
    ),
)
catlav = CatLAV(catlav_settings)
```

`supplier_packages` и `supplier_modules` можно сочетать. Повтор одного
нормализованного supplier name приводит к `DuplicateSupplierError`.

Для тестов или приложения с уже созданными config objects discovery можно
обойти:

```python
from application.catalog_config.response_kinds import RESPONSE_KINDS
from catlav import CatLAV, SupplierRegistry


registry = SupplierRegistry(response_kinds=RESPONSE_KINDS).register(
    supplier_config
)
catlav = CatLAV(registry=registry)
```

Библиотека не содержит имён поставщиков: все registration sources выбирает
приложение.

## Runtime variables и credentials

Supplier configs содержат только имена credential variables и placeholders.
Приложение само читает `.env`, environment variables или secret store и
передаёт mapping через `variables=`.

Текущему временному приложению нужны:

| Supplier | Request ID | Variables |
| --- | --- | --- |
| ERC | `catalog` | `erc_email`, `erc_pass`, `erc_catalog_url` |
| ERC | `currency` | `erc_email`, `erc_pass`, `erc_currency_url` |
| ERC | `groups` | `erc_email`, `erc_pass`, `erc_groups_url` |
| MTI | `catalog` | `mti_id`, `mti_key`, `mti_catalog_url`; optional `mti_warehouse` |
| MTI | `groups` | `mti_categories_key`, `mti_groups_url` |
| MUK | `catalog` | `muk_sid`, `muk_catalog_url` |
| MUK | `currency` | `muk_sid`, `muk_currency_url` |
| MUK | `groups` | `muk_sid`, `muk_groups_url` |
| ASB | `catalog` | `asbis_user`, `asbis_pass`, `asb_catalog_url` |

Текущее приложение считает supplier endpoints приватной конфигурацией, хотя
сама библиотека этого не требует. Поэтому tracked `transport.py` содержит
только URL placeholders, `.env.example` — пустые имена переменных, а реальные
адреса находятся в ignored `application/.env`.

MUK URL variables являются шаблонами и могут содержать `{muk_sid}`.
Supplier-owned URL preparation functions разрешают этот внутренний placeholder
до общей подстановки request rule.

Пример application-owned загрузки:

```python
from dotenv import dotenv_values

from application.catalog_config.request_ids import RequestId
from application.runtime import catlav


secrets = dotenv_values("application/.env")
own_products = catlav.fetch_and_map(
    "erc",
    RequestId.catalog,
    variables=secrets,
)
```

`catlav/` не читает `.env` и не должен зависеть от `python-dotenv`.

## Локальные команды

Editable install:

```powershell
python -m pip install -e .
```

Установить application-only helpers и подготовить credentials:

```powershell
python -m pip install -r application\requirements.txt
Copy-Item application\.env.example application\.env
```

Безопасная точка входа только показывает зарегистрированных поставщиков:

```powershell
python -m application
```

Локальный smoke test не обращается к supplier endpoints:

```powershell
python -m application.smoke_test
```

## Реальный web smoke test

`application/web_smoke_test.py` последовательно выполняет заявленные web
requests четырёх supplier configs:

- ASB: `catalog`; `extended` можно включить в transport config;
- ERC: `catalog`, `currency`, `groups`;
- MTI: `catalog`, `groups`;
- MUK: `catalog`, `currency`, `groups`.

После заполнения `application/.env`:

```powershell
python -m application.web_smoke_test
```

Другой credentials file:

```powershell
python -m application.web_smoke_test --env-file D:\path\to\.env
```

Полезные варианты:

```powershell
python -m application.web_smoke_test --only erc.catalog --only mti.groups
python -m application.web_smoke_test --timeout 300
python -m application.web_smoke_test --system-trust
python -m application.web_smoke_test --fail-fast
```

Catalog responses проходят configured parse/map pipeline; groups парсятся в
group rows. Transport-only kind `rate` (request ID `currency`) и `extended`
декодируются, проверяются на supplier error и должны быть непустыми.

Скрипт не печатает request variables и маскирует загруженные secret values в
сообщениях об ошибках. Тем не менее реальный web smoke следует запускать
отдельно и только осознанно: supplier endpoints бывают медленными и
нестабильными.
