# ADR-0001: граница library/application

- Статус: Accepted
- Дата фиксации: 2026-07-29

## Контекст

CatLAV возник как прототип приложения с четырьмя поставщиками. Общий engine,
supplier-specific configs, secrets loading и целевая схема `OwnKey` находились
слишком близко друг к другу. Это мешало устанавливать и проверять общий код как
библиотеку и создавало риск появления branches по именам поставщиков.

## Решение

Репозиторий временно содержит два слоя:

- `catlav/` — устанавливаемая библиотека;
- `application/` — временное приложение и owner конфигураций ASB, ERC, MTI,
  MUK, `OwnKey`, credentials loading и environment policy.

Зависимость направлена только `application → catlav`. Библиотека не импортирует
приложение, не читает `.env` и не знает supplier names. Supplier configs
регистрируются декларативно через `CatLAVSettings` либо явно через
`SupplierRegistry`.

## Последствия

Положительные:

- `pip install -e .` устанавливает только reusable package;
- новый supplier обычно добавляется новым application config package;
- library tests не зависят от secrets или endpoints;
- временное приложение можно позднее вынести в отдельный репозиторий.

Ограничения:

- `application/` пока остаётся рядом с библиотекой;
- own mapping нельзя использовать без application-owned descriptor;
- настройка credentials, TLS, retry и persistence повторяется в каждом
  самостоятельном приложении осознанно.

## Рассмотренные варианты

Монолитное приложение отклонено: оно сохраняет исходную двойственность и
затрудняет повторное использование engine.

Supplier configs внутри библиотеки отклонены: тогда библиотека снова получает
знания о конкретных поставщиках, их секретах и прикладной схеме.

Plugin framework с отдельным lifecycle отклонён как преждевременная
универсализация. Текущей задаче достаточно import-based регистрации config
packages.

## Связанные документы

- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [Настройка приложения](../application-setup.md)
- [Code tour регистрации](../code-tours/registration.md)

