# ADR-0007: application-owned request IDs

- Статус: Accepted
- Дата: 2026-08-10
- Уточняет: [ADR-0002](0002-request-id-response-kind.md) и
  [ADR-0005](0005-application-owned-response-kinds.md)

## Контекст

Request ID остаётся именем конкретного transport rule и не определяет
семантику ответа. Однако текущее application уже повторяет один набор имён
`catalog`, `currency`, `groups` в supplier configs и прикладных вызовах.
Произвольные строковые ключи позволяют опечатке создать новый request ID,
который обнаружится только при обращении к нему.

В отличие от response kinds, request IDs не связывают несколько секций
supplier config. Поэтому generic library не обязана знать их допустимый набор.

## Решение

Текущее application объявляет `RequestId` как собственный `StrEnum` в
`application/catalog_config/request_ids.py`. Supplier transport configs
используют его members как ключи `REQUESTS`; каждый supplier реализует нужное
ему подмножество application vocabulary.

Application contract test проверяет, что все фактические request keys являются
members `RequestId` и входят в `REQUEST_IDS`. Добавление нового прикладного
request ID требует сначала расширить этот vocabulary.

`CatLAVSettings` и `SupplierRegistry` не получают `request_ids`: библиотека
по-прежнему принимает application-defined строки и не навязывает другим
приложениям глобальный request vocabulary.

Request ID и response kind остаются независимыми. Каждый request rule явно
задаёт `response_kind`; одно имя не вычисляется из другого. Например,
`RequestId.currency` имеет `ResponseKind.rate`.

## Последствия

Положительные:

- опечатки в текущих supplier configs обнаруживаются статически или contract
  test до supplier I/O;
- transport configs и application call sites используют один vocabulary;
- поддерживаемые supplier подмножества остаются видимыми в `REQUESTS`;
- public API библиотеки и config format не изменяются.

Ограничения:

- registry сам по себе не проверяет request ID против application vocabulary;
- динамически загруженный config вне текущего application может использовать
  обычные строки;
- наличие ID в vocabulary не означает, что его поддерживает каждый supplier.

## Рассмотренные варианты

Передавать `request_ids` через `CatLAVSettings` отклонено на текущем этапе:
library не использует request ID для перекрёстной адресации config sections, а
application-level enum и contract test уже дают требуемую дисциплину.

Оставить только строковые литералы отклонено: повторяющийся фактический
vocabulary остался бы неявным и незащищённым от опечаток.

Связать каждый request ID с единственным response kind в enum отклонено: один
request ID выбирает transport rule конкретного supplier, а его semantic kind
должен оставаться явным полем rule.

## Связанные документы

- [Настройка приложения](../application-setup.md)
- [Конфигурация](../configuration.md)
- [Добавление поставщика](../adding-supplier.md)
