# Composition приложения

Этот документ описывает generic контракт приложения, использующего CatLAV.
Конкретная own schema, suppliers, credentials и smoke-команды принадлежат
самому приложению. Рабочий пример находится в отдельном репозитории
[CatApp](https://github.com/Prevalex/CatApp).

Для CatLAV 0.2 приложение переводит field mappings на `(record, context)` и
передаёт уже подготовленные ресурсы через `context=`. Transport variables
и credentials остаются отдельными. Формат контекста и миграция:
[Mapping context](../SUPPLIER_CONFIG.md#mapping-context).

## Разделить declarations и runtime

Рекомендуемая структура:

```text
my_application/
├── runtime.py
└── catalog_config/
    ├── schema.py
    ├── request_ids.py
    ├── response_kinds.py
    ├── settings.py
    └── suppliers/
        └── <supplier>/
```

`catalog_config/settings.py` объявляет settings, но не создаёт facade:

```python
from catlav import CatLAVSettings

from .response_kinds import RESPONSE_KINDS


catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_modules=("my_application.catalog_config.suppliers.demo",),
)
```

`runtime.py` выполняет composition:

```python
from catlav import CatLAV

from .catalog_config.settings import catlav_settings


catlav = CatLAV(catlav_settings)
```

Импорт schema/vocabularies/settings не должен создавать facade, читать
credentials или выполнять supplier I/O.

## Registration sources

- `supplier_modules` импортирует только точные dotted module names;
- `supplier_packages` импортирует parent package и его непосредственные child
  packages;
- оба механизма можно сочетать;
- каждый зарегистрированный module экспортирует `supplier_config`;
- повтор нормализованного supplier name приводит к
  `DuplicateSupplierError`.

Registry создаётся синхронно в `CatLAV(settings)` и проверяет request,
parser и mapping response kinds до сетевого запроса. Dotted import names не
являются filesystem paths.

Для незавершённых supplier packages предпочтительнее `supplier_modules`:
заготовка может находиться в source tree, но не станет runtime dependency до
явного включения.

## Request IDs и response kinds

Request IDs принадлежат приложению и используются как ключи
`supplier_config["requests"]`. Response kinds также объявляет приложение и
передаёт через `CatLAVSettings.response_kinds`.

Это независимые пространства имён. Например, requests `daily_price` и
`warehouse_stock` могут иметь общий kind `catalog`, а request `currency` —
kind `rate`. Registry проверяет kind каждого request и ключи `parsers` и
`mappings`.

## Credentials

Supplier configs содержат placeholders и `required_variables`, но не реальные
секреты. Приложение читает `.env`, environment variables или secret store и
передаёт values через `variables=`:

```python
records = catlav.fetch_and_map(
    "demo",
    "daily_catalog",
    variables={
        "demo_token": token,
        "demo_catalog_url": catalog_url,
    },
)
```

CatLAV не загружает `.env` и не выбирает TLS, proxy, retry или masking policy.
Diagnostic dumps могут содержать секреты и должны оставаться ignored.

## Проверки приложения

Application repository должен отдельно проверять:

- выбранный набор registered suppliers;
- request/response vocabularies;
- import safety config modules;
- supplier parsers и mappings на минимальных offline samples;
- fake HTTP transport без реальных endpoints;
- application-owned own schema и business rules.

Реальный web smoke запускается отдельно и не является обычным unit test.
