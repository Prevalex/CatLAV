# ADR-0004: явная диагностическая обёртка и offline replay

- Статус: Accepted
- Дата фиксации: 2026-07-29

## Контекст

Supplier endpoints медленные и нестабильные. Для поиска ошибок нужны
подготовленный request, raw response, metadata и decoded result. Если встроить
запись в каждый transport rule или всегда включать её в engine, диагностика
станет скрытым побочным эффектом и supplier configs начнут содержать локальную
filesystem policy.

## Решение

Диагностика включается явно приложением: `DumpingClient` оборачивает
requests-compatible synchronous client и передаётся через `client=`.

Обёртка пишет request, raw body, response metadata и decoded artifact в явно
выбранный каталог. Masking включён по умолчанию, но не считается гарантией
отсутствия supplier-specific secrets.

Offline replay выполняется обычным `source="file"` request rule с теми же
parser и mapping.

## Последствия

Положительные:

- обычный engine не пишет файлы;
- место, prefix, masking и overwrite policy выбирает приложение;
- проблема parsing/mapping воспроизводится без повторного HTTP request;
- fake client и real `requests.Session` используют один интерфейс.

Ограничения:

- dump может содержать секреты даже при masking;
- filesystem errors диагностической записи превращают request в ошибочный;
- `DumpingClient` относится только к синхронным requests-compatible clients.

## Рассмотренные варианты

Всегда писать dumps в engine отклонено из-за скрытого I/O и невозможности
выбрать application policy.

Поместить dump path и masking в supplier config отклонено: эти параметры не
характеризуют поставщика и не должны переноситься между приложениями.

Хранить только `str(result)` отклонено: этого недостаточно, чтобы различить
transport, raw decoding и последующую mapping error.

## Связанные документы

- [Отладка и offline replay](../debugging.md)
- [Code tour dumps/replay](../code-tours/dumps-and-replay.md)
- [Исполняемый replay example](../../examples/dumping_replay.py)

