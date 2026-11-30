# Карта проекта CatLAV

Этот файл — краткий навигатор по устанавливаемой библиотеке CatLAV. Подробные
руководства перечислены в [индексе документации](docs/index.md).

## Назначение и граница

CatLAV загружает HTTP или file responses, декодирует их, применяет
настроенные parser/mapping stages и возвращает application-owned данные.
Структура поставщика описывается конфигурацией; общий engine не ветвится по
supplier name.

```text
application-owned config
→ request rule by request ID
→ HTTP/file loader
→ shared decoder
→ parser by response kind
→ optional mapping by response kind
→ application-owned result
```

Mapping API 0.2 принимает подготовленные справочники через `context=`.
Для каждого вызова создаётся `MappingContext`, который передаётся field rules
как второй аргумент. Контекст и transport variables независимы; автоматическая
загрузка ресурсов пока не выполняется. Канонический контракт:
[Mapping context](SUPPLIER_CONFIG.md#mapping-context).

Основной код репозитория — библиотека, authoring CLI, generic examples и
их tests. Рабочее приложение с ASB, ERC, MTI, MUK, WIP DEPS,
own-схемой и credentials policy вынесено в отдельный репозиторий
[CatApp](https://github.com/Prevalex/CatApp).

Поставляемая копия application configs находится в `catlav_recat_config/` и
проверяется на совместимость с текущим mapping API. Она остаётся отдельным
config package; подробнее о границе — в [ARCHITECTURE.md](ARCHITECTURE.md).

Зависимость направлена только `CatApp/application → catlav`. `catlav/` не
импортирует CatApp, не знает конкретных поставщиков, не читает `.env` и не
владеет request/response vocabularies приложения.

## Карта каталогов

| Путь | Ответственность |
| --- | --- |
| `catlav/` | Публичная библиотека и общий data-driven pipeline |
| `catlav/engine.py` | Request preparation, loading, decoding, parsing и mapping |
| `catlav/application.py` | Generic facade `CatLAV` и `CatLAVSettings` |
| `catlav/registry.py` | Import-based registration и config validation |
| `catlav/schema.py` | `FieldSpec` и `ProductDescriptor` |
| `catlav/context.py` | Контекст справочников для одной mapping-операции |
| `catlav/dumping.py` | Диагностическая запись и offline replay |
| `catlav_scaffold/` | Устанавливаемый authoring CLI `catlav-scaffold` |
| `examples/` | Самодостаточные offline application examples |
| `tests/` | Library API, engine, registry, scaffold и docs contracts |
| `docs/decisions/` | ADR с причинами устойчивых решений |
| `docs/code-tours/` | Переходы по generic runtime-коду |

## Публичные точки входа

Высокоуровневый facade:

- `CatLAV.fetch()` — загрузить и декодировать request;
- `CatLAV.fetch_and_parse()` — дополнительно применить parser;
- `CatLAV.fetch_and_map()` — дополнительно применить mapping;
- `CatLAV.parse()` и `CatLAV.parse_and_map()` — обработать decoded data.

Низкоуровневые функции принимают supplier config напрямую:

- `fetch_response()`, `fetch_and_parse_response()`,
  `fetch_and_map_response()`;
- `parse_response()`, `parse_and_map_response()`, `map_records()`;
- `validate_response()`.

Регистрация и authoring:

- `CatLAVSettings`, `SupplierRegistry`, `DumpingClient`;
- `catlav-scaffold own` и `catlav-scaffold supplier`;
- `python -m catlav_scaffold` — module entry point CLI.

Экспортируемый runtime API перечислен в [catlav/__init__.py](catlav/__init__.py).

## Главные инварианты

- Request ID выбирает transport rule; response kind выбирает семантическую
  обработку. Одно имя нельзя выводить из другого.
- Допустимые response kinds объявляет приложение через
  `CatLAVSettings.response_kinds`.
- Наличие parser и mapping определяется соответствующими config sections, а
  не именем kind.
- HTTP и file sources используют общие decoders.
- `fetch_response()` возвращает decoded response; supplier-level error
  проверяется parsing API или явным `validate_response()`.
- Conversion pipeline не изменяет входные supplier records.
- Library не читает secrets и не выполняет persistence или транзакционные
  supplier operations.

## Проверки

```powershell
python -m pytest
python -m ruff check catlav catlav_scaffold tests tools examples --select E9,F
python -m mypy catlav catlav_scaffold examples tests\test_file_sources.py tests\test_dumping_client.py tests\test_examples.py tests\test_documented_contracts.py --ignore-missing-imports --explicit-package-bases
python -m compileall -q catlav catlav_scaffold tests tools examples
git diff --check
```

Library tests не обращаются к реальным supplier endpoints. Application
offline/web smoke принадлежат CatApp.

## Что читать

1. Этот файл.
2. [Глоссарий](docs/glossary.md).
3. [Поток данных](docs/data-flow.md).
4. [Архитектурная граница](ARCHITECTURE.md).
5. [CatLAV facade](catlav/application.py) и [engine](catlav/engine.py).
6. Один [offline example](examples/README.md).
7. [Contract tests](tests/test_application_contract.py).

Практические руководства:

- [полный supplier configuration contract](SUPPLIER_CONFIG.md);
- [transport, parser и mapping](docs/configuration.md);
- [composition приложения](docs/application-setup.md);
- [добавление поставщика](docs/adding-supplier.md);
- [diagnostic dumps и replay](docs/debugging.md);
- [архитектурные решения](docs/decisions/README.md).
