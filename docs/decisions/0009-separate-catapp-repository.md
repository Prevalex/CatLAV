# ADR-0009: отдельный репозиторий CatApp

- Статус: Accepted
- Дата фиксации: 2026-08-15
- Завершает: [ADR-0001](0001-library-application-boundary.md)

## Контекст

После логического разделения library/application каталог `application/`
временно оставался в CatLAV. Он не входил в distribution, но application
configs, samples, smoke tests и часть contract tests продолжали находиться в
репозитории библиотеки. Из-за этого library checkout создавал ложное
впечатление владения конкретными suppliers и требовал согласованно менять две
разные области ответственности.

Public API стабилизирован: приложение зависит только от `catlav`, а библиотека
не импортирует application code. Для приложения создан самостоятельный GitHub
repository CatApp; оба checkout могут оставаться sibling workspace roots для
локальной разработки.

## Решение

- Перенести package `application`, supplier configs, samples, application
  smoke tests и application-specific tests в CatApp.
- CatApp объявляет package dependency `catlav>=0.1.0,<0.2`; локальная
  разработка сначала устанавливает sibling CatLAV через editable install.
- Оставить Python import root `application`, чтобы физический перенос не стал
  breaking rename application modules.
- В CatApp регистрировать готовых suppliers через явный `supplier_modules`.
  Незавершённый DEPS хранится рядом, но не попадает в runtime до реализации
  mapping и offline tests.
- В CatLAV оставить только generic examples, fixtures и library contracts.
- Application-specific credentials, endpoints и web smoke policy
  документировать в CatApp; generic composition contract — в CatLAV.

## Последствия

Положительные:

- Git history, releases, issues и CI библиотеки и приложения независимы;
- CatLAV tests больше не требуют конкретную own schema или supplier configs;
- приложение может развиваться и добавлять suppliers без library commit;
- два репозитория всё ещё можно изменять и проверять вместе в multi-root
  Codex workspace.

Ограничения:

- согласованное изменение API требует двух отдельных commits и CI runs;
- CatApp development environment должен явно установить подходящую версию
  CatLAV;
- cross-repository change не имеет атомарного Git commit.

## Инварианты

- Направление зависимости остаётся только `CatApp → CatLAV`.
- CatLAV не знает supplier names, application response kinds, OwnKey и
  credentials policy.
- Supplier-specific branches в library запрещены.
- Request IDs и response kinds остаются независимыми application-owned
  пространствами имён.

## Связанные документы

- [Архитектура](../../ARCHITECTURE.md)
- [Карта проекта](../../PROJECT_MAP.md)
- [Composition приложения](../application-setup.md)
