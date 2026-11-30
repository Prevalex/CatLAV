# CatLAV: Catalogs via Local As View

CatLAV — устанавливаемая Python-библиотека для data-driven загрузки,
декодирования, разбора и преобразования supplier responses. Transport,
supplier schema и mapping задаются конфигурацией; общий engine не содержит
ветвлений по именам поставщиков.

Репозиторий содержит:

- `catlav/` — runtime library;
- `catlav_scaffold/` — CLI для создания application-owned конфигураций;
- `catlav_recat_config/` — packaged copy of the ReCat supplier configuration,
  copied from CatApp for ReCat integration;
- `examples/` — самодостаточные offline examples;
- `tests/` — library contracts, examples и совместимость поставляемой конфигурации.

Рабочее приложение и конфигурации ASB/ERC/MTI/MUK/DEPS находятся в отдельном
репозитории [CatApp](https://github.com/Prevalex/CatApp). CatApp остается
местом отладки и модификации application config; `catlav_recat_config` является
снимком этой конфигурации, который можно импортировать из ReCat без зависимости
от отдельного checkout CatApp.

## Установка

В версии **0.2** field mappings используют `(record, context)` вместо одного
аргумента. Уже подготовленные справочники передаются через `context=`; загрузки
по зависимостям пока нет. См. [контракт и миграцию](SUPPLIER_CONFIG.md#mapping-context).

```powershell
python -m pip install catlav
```

Для разработки:

```powershell
python -m pip install -e ".[dev]"
```

Optional XLSX support:

```powershell
python -m pip install -e ".[xlsx]"
```

Установка добавляет `catlav-scaffold`; эквивалентный module entry point —
`python -m catlav_scaffold`.

## Composition приложения

Приложение объявляет semantic vocabulary и supplier config modules:

```python
from catlav import CatLAV, CatLAVSettings


settings = CatLAVSettings(
    response_kinds=("catalog", "groups", "rate"),
    supplier_modules=("my_application.suppliers.demo",),
)
catlav = CatLAV(settings)
```

После registration facade предоставляет три уровня выполнения:

```python
decoded = catlav.fetch("demo", "daily_catalog", variables=secrets)
supplier_records = catlav.fetch_and_parse(
    "demo", "daily_catalog", variables=secrets
)
own_records = catlav.fetch_and_map(
    "demo", "daily_catalog", variables=secrets
)
```

Второй аргумент этих методов — application-defined `request_id`. Его request
rule содержит независимый `response_kind`, который адресует parser/mapping.
Библиотека не выводит одно имя из другого и не содержит фиксированного
vocabulary.

Низкоуровневые `fetch_*_response`, `parse_*_response` и `map_records`
принимают supplier config напрямую. Полный transport/parser/mapping contract
описан в [docs/configuration.md](docs/configuration.md).

## Минимальный request rule

```python
REQUESTS = {
    "daily_catalog": {
        "response_kind": "catalog",
        "source": "http",
        "method": "GET",
        "url": "https://supplier.example/api/catalog",
        "response_format": "json",
        "params": {"token": "{supplier_token}"},
        "required_variables": ("supplier_token",),
        "timeout": 120,
    },
}
```

HTTP и file sources используют одни decoders для JSON, XML, text, bytes, CSV
и XLSX. Наличие `parsers[response_kind]` и `mappings[response_kind]`
определяет доступную глубину обработки.

## Граница ответственности

CatLAV загружает, декодирует, валидирует config contracts, парсит и выполняет
mapping. Приложение выбирает suppliers, владеет own schema и vocabularies,
читает secrets и определяет TLS/retry/persistence/scheduling policy.

Подробности: [ARCHITECTURE.md](ARCHITECTURE.md) и
[PROJECT_MAP.md](PROJECT_MAP.md).

## Проверки

```powershell
python -m pytest
python -m ruff check catlav catlav_scaffold tests tools examples --select E9,F
python -m mypy catlav catlav_scaffold examples tests\test_file_sources.py tests\test_dumping_client.py tests\test_examples.py tests\test_documented_contracts.py --ignore-missing-imports --explicit-package-bases
python -m compileall -q catlav catlav_scaffold tests tools examples
git diff --check
```

Unit tests и examples работают offline. Реальные supplier smoke tests
принадлежат приложениям, а не библиотеке.

## Документация

- [полный supplier configuration guide](SUPPLIER_CONFIG.md);
- [индекс документации](docs/index.md);
- [термины](docs/glossary.md);
- [data flow и ошибки](docs/data-flow.md);
- [composition приложения](docs/application-setup.md);
- [добавление поставщика](docs/adding-supplier.md);
- [diagnostic dumps и replay](docs/debugging.md);
- [ADR и code tours](docs/index.md);
- [offline examples](examples/README.md).

## Ограничения

- HTTP API синхронный.
- Library не выполняет reservation, invoice, shipment и другие
  транзакционные supplier operations.
- Credentials, supplier endpoints и diagnostic dumps не являются данными
  библиотеки.
