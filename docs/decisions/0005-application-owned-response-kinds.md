# ADR-0005: application-owned response kinds

- Статус: Accepted
- Дата: 2026-07-29
- Уточняет: [ADR-0002](0002-request-id-response-kind.md)

## Контекст

ADR-0002 отделил request ID от semantic response kind, но допустимый набор
`catalog`, `groups`, `currency`, `extended` оставался `Literal` и runtime set
внутри `catlav.engine`. Поэтому библиотека всё ещё определяла предметный
словарь приложения и не позволяла другому приложению добавить собственный kind
без изменения library code.

Catalog compatibility helpers также сохраняли слово `catalog` в public API
библиотеки, хотя generic fetch/parse/map API уже стабилизировался.

## Решение

Каждое приложение объявляет собственный `StrEnum` response kinds и передаёт
его значения через `CatLAVSettings.response_kinds`.

Request IDs не входят в этот enum: application задаёт их отдельно ключами
`supplier_config["requests"]`. Совпадение request ID с response kind
разрешено, но не интерпретируется библиотекой; несколько request IDs могут
объявлять один kind.

`SupplierRegistry` хранит этот словарь и при регистрации проверяет:

- `response_kind` каждого request rule;
- ключи секции `parsers`;
- ключи секции `mappings`.

Kinds должны быть непустыми canonical lowercase strings. Supplier config может
реализовать любое подмножество application vocabulary.

Низкоуровневый engine нормализует только форму имени и не знает допустимого
набора. Прямой вызов engine с незарегистрированным config сознательно обходит
application-level validation.

Library-owned `ResponseKind` и catalog compatibility helpers удаляются.
Application использует generic fetch/parse/map API и собственный enum.

## Последствия

Положительные:

- другое приложение объявляет любое число semantic kinds без изменения
  `catlav`;
- ошибки undeclared kinds обнаруживаются при startup registration до HTTP I/O;
- enum защищает application configs от строковых опечаток;
- request ID остаётся независимым: например, request `"currency"` может
  объявлять kind `ResponseKind.rate`.

Ограничения:

- это coordinated breaking change public API;
- приложение обязано передать vocabulary при создании settings/registry;
- зарегистрированные config mappings считаются неизменяемыми после startup;
- direct low-level engine calls отвечают за свой vocabulary самостоятельно.

## Удалённый compatibility API

- `catlav.ResponseKind`;
- `fetch_catalog_to_own()`;
- `parse_catalog_to_own()`;
- `convert_products_to_own()`;
- `CatLAV.fetch_catalog()`;
- `CatLAV.parse_catalog()`.

## Рассмотренные варианты

Произвольные строки без application declaration отклонены: опечатки
обнаруживались бы только при первом parse/map вызове.

Повторять допустимый набор в каждом supplier config отклонено: это создало бы
несколько источников истины.

Передавать allowed kinds во все low-level engine functions отклонено: policy
приложения загрязнила бы generic API и каждый внутренний переход pipeline.

## Связанные документы

- [Настройка приложения](../application-setup.md)
- [Конфигурация](../configuration.md)
- [Code tour регистрации](../code-tours/registration.md)
