# Граница CatLAV и приложений

## Текущее состояние

CatLAV и рабочее приложение физически разделены:

```text
CatLAV repository                 CatApp repository
├── catlav/         ◀──────────── application/
├── catlav_scaffold/   imports public API and owns configs
├── examples/
└── tests/
```

CatLAV распространяет reusable runtime package и authoring CLI. CatApp
владеет own schema, конкретными supplier configs, request/response
vocabularies, credentials loading и runtime policy. Решение о физическом
разделении зафиксировано в [ADR-0009](docs/decisions/0009-separate-catapp-repository.md).

Для интеграции ReCat в этом checkout также есть package
`catlav_recat_config/`. Это поставляемый снимок CatApp `application/` под
отдельным import root. Он нужен ReCat как стабильная supplier-config
dependency, но не меняет generic boundary: `catlav/` не импортирует
`catlav_recat_config/`, а общий engine по-прежнему не знает supplier names.

## Правила зависимости

- `catlav/` зависит только от стандартной библиотеки и dependencies из
  `pyproject.toml`.
- `catlav/` не импортирует CatApp и не знает его package names.
- `catlav/` не импортирует `catlav_recat_config/`; ReCat или другое
  приложение импортирует этот config package явно.
- `catlav/` не импортирует `catlav_scaffold/`.
- `catlav_scaffold/` может динамически импортировать только явно переданный
  application module во время authoring.
- Приложение импортирует публичный API установленного package `catlav`.
- Секреты передаются приложением через `variables`; библиотека не читает
  `.env` и не выбирает TLS, retry, persistence или scheduling policy.
- Supplier-specific правила остаются application-owned config modules; новый
  supplier не требует branch в `catlav/engine.py`.

## Runtime composition

Field mapping API 0.2 принимает `(record, context)`. CatLAV обеспечивает
отдельный `MappingContext` на вызов; приложение владеет именами, форматом и
подготовкой ресурсов. Это добавляет общий механизм передачи справочников без
зависимости engine от supplier names, own schema или taxonorm. Решение:
[ADR-0010](docs/decisions/0010-mapping-context.md).

Приложение объявляет допустимые response kinds и import sources:

```python
from catlav import CatLAV, CatLAVSettings


settings = CatLAVSettings(
    response_kinds=("catalog", "groups"),
    supplier_modules=("my_app.suppliers.demo",),
)
catlav = CatLAV(settings)
```

`CatLAV(settings)` синхронно создаёт in-memory registry, импортирует только
указанные modules/packages и проверяет request/parser/mapping kinds до I/O.
Импорт config module обязан быть безопасным: без credentials loading, facade
construction и supplier requests.

`supplier_modules` содержит точные dotted module names. `supplier_packages`
содержит parent packages, непосредственные child packages которых нужно
обнаружить. Это import names, не filesystem paths.

## Public API levels

1. `CatLAV` — facade по supplier name.
2. `SupplierRegistry` — in-memory config registry.
3. `fetch_*`, `parse_*`, `map_records` — engine functions для прямой работы с
   config mapping.
4. `FieldSpec`, `ProductDescriptor` и converters — building blocks configs.
5. `DumpingClient` — явная диагностическая HTTP wrapper.

`catlav-scaffold` — отдельная authoring surface и не экспортируется из
`catlav.__init__`.

## Семантические инварианты

- Application-defined request ID адресует один transport rule.
- Обязательный `response_kind` этого rule адресует application-declared
  semantic parser/mapping sections.
- Request IDs и response kinds независимы даже при совпадении строк.
- Registry проверяет response kinds при startup; общий engine не содержит их
  фиксированного списка.
- Доступная глубина обработки определяется наличием parser/mapping section.
- Source (`http`/`file`) и response format независимы.
- Diagnostic recording подключается явным `client`, а не supplier config.

## История миграции

- [x] Создан устанавливаемый package `catlav`.
- [x] Общий engine отделён от supplier configs и own schema.
- [x] Добавлена declarative import-based registration.
- [x] Request/response vocabularies переданы application.
- [x] Scaffold распространён как отдельный authoring package.
- [x] `application/` и application-specific tests перенесены в CatApp.
- [x] CatLAV tests и docs не требуют checkout CatApp.
