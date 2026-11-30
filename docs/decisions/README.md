# Архитектурные решения

ADR фиксируют не полный контракт, а причину устойчивого архитектурного
решения, рассмотренные варианты и последствия. Подробные текущие контракты
остаются в тематических документах из [общего индекса](../index.md).

Статусы:

- `Accepted` — решение действует;
- `Superseded` — заменено более новым ADR;
- `Deprecated` — сохраняется только на переходный период.

Принятые решения:

1. [ADR-0001: граница library/application](0001-library-application-boundary.md).
2. [ADR-0002: request ID, response kind и configured stages](0002-request-id-response-kind.md).
3. [ADR-0003: общие decoders для HTTP и file sources](0003-shared-decoding-pipeline.md).
4. [ADR-0004: явная диагностическая обёртка и offline replay](0004-diagnostic-wrapper-and-replay.md).
5. [ADR-0005: application-owned response kinds](0005-application-owned-response-kinds.md).
6. [ADR-0006: application catalog configuration boundary](0006-application-catalog-config-boundary.md).
7. [ADR-0007: application-owned request IDs](0007-application-owned-request-ids.md).
8. [ADR-0008: distributed scaffold CLI outside runtime API](0008-distributed-scaffold-cli.md).
9. [ADR-0009: отдельный репозиторий CatApp](0009-separate-catapp-repository.md).
10. [ADR-0010: явный контекст для field mapping](0010-mapping-context.md).

Новые ADR добавляются отдельным нумерованным файлом. Принятое решение не
переписывается задним числом: изменение направления оформляется новым ADR со
ссылкой на заменённое.
