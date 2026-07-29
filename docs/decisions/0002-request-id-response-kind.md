# ADR-0002: request ID, response kind и configured stages

- Статус: Accepted
- Дата фиксации: 2026-07-29

> Уточнение от 2026-07-29: разделение request ID и response kind остаётся
> действующим. Library-owned фиксированный набор kinds заменён
> application-owned vocabulary в [ADR-0005](0005-application-owned-response-kinds.md).

## Контекст

Исторические request IDs `cat`, `grp`, `cur`, `ext` одновременно выглядели как
имя transport request и как команда engine. Это связывало прикладные имена с
алгоритмом обработки и мешало добавлять несколько запросов одного назначения.

## Решение

У request rule есть две независимые координаты:

- application-defined request ID выбирает конкретный transport rule;
- обязательный `response_kind` описывает application-declared семантику
  результата.

Application самостоятельно именует обе координаты. CatLAV не вводит
`RequestKind`, не требует совпадения имён и не вычисляет одно из другого.
Один response kind может использоваться несколькими request IDs.

Parser и mapping хранятся в `parsers[response_kind]` и
`mappings[response_kind]`. Глубину выполнения выбирает вызываемый API:

- fetch — только transport и decoding;
- fetch-and-parse — дополнительно parser;
- fetch-and-map — дополнительно mapping.

Имя kind не включает специальный branch engine. Любой declared kind может
иметь parser и mapping, если они нужны приложению.

## Последствия

Положительные:

- request IDs можно выбирать по предметному смыслу;
- request IDs и response kinds можно называть независимо;
- несколько requests могут иметь один kind;
- transport, parsing и mapping проверяются отдельно;
- generic API применим не только к catalog.

Ограничения:

- каждый request обязан явно объявлять `response_kind`;
- при нескольких requests одного kind `resolve_request_id()` требует явно
  выбрать request;
- отсутствие parser или mapping обнаруживается только при запросе
  соответствующей глубины обработки.

## Рассмотренные варианты

Определять kind по request ID отклонено: convention снова становится скрытым
контрактом.

Создать отдельный метод engine для каждого kind отклонено: это возвращает
special cases и препятствует использованию общей схемы для `extended` или
другого application kind.

Разрешить произвольные строки без application declaration отклонено:
vocabulary должен иметь один источник истины и проверяться до runtime I/O.

## Связанные документы

- [Конфигурация](../configuration.md)
- [Поток данных](../data-flow.md)
- [Code tour pipeline](../code-tours/fetch-parse-map.md)
