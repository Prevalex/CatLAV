# ADR-0006: application catalog configuration boundary

- Статус: Accepted
- Дата: 2026-07-31
- Уточняет: [ADR-0001](0001-library-application-boundary.md)

## Контекст

После выделения библиотеки application продолжало владеть own schema,
response vocabulary и supplier configs, но эти декларации находились в разных
частях package: `response_kinds.py` и `settings.py` лежали рядом с application
entry points, а own schema и suppliers — в `supplier_config/`.

Кроме того, прежний `settings.py` одновременно объявлял `CatLAVSettings` и
создавал `CatLAV`, смешивая конфигурацию с runtime composition. Имя
`supplier_config` стало неточным: package содержал не только поставщиков, но и
общую own-модель приложения.

## Решение

Все декларации каталожного pipeline хранятся в application-owned package
`catalog_config`:

```text
catalog_config/
├── schema.py
├── response_kinds.py
├── settings.py
└── suppliers/
```

- `schema.py` владеет `OwnKey`, `OWN_FIELDS` и presentation metadata;
- `response_kinds.py` владеет semantic vocabulary;
- `settings.py` только объявляет `CatLAVSettings`;
- `suppliers/` содержит discoverable supplier packages.

Создание facade выполняется отдельно в `application/runtime.py`. Импорт
`application` или `application.catalog_config` не создаёт registry и не
импортирует supplier packages.

`catalog_config` является рекомендуемым именем по умолчанию, но библиотека не
зависит от него: другое приложение передаёт собственные dotted package names
через `CatLAVSettings`.

## Последствия

Положительные:

- configuration tree можно изучать, генерировать и тестировать отдельно от
  application startup;
- собственная схема и supplier schemas имеют симметричные `schema.py`;
- runtime side effect создания registry имеет одну явную точку;
- имя package отражает own schema, vocabulary и suppliers, а не только
  supplier configs;
- scaffold generator получает устойчивые стандартные paths
  `catalog_config/schema.py` и `catalog_config/suppliers/`.

Ограничения:

- application imports изменены без compatibility modules;
- supplier discovery path стал
  `application.catalog_config.suppliers`;
- own schema должна быть достаточно стабильна до генерации supplier mappings;
- `.env`, smoke tests и scheduling остаются application runtime concerns и не
  переносятся в `catalog_config`.

## Рассмотренные варианты

Оставить response vocabulary и settings в корне `application/` отклонено:
граница configuration/runtime оставалась бы визуально неясной.

Объединить own schema, response kinds, settings и facade в одном `schema.py`
отклонено: у этих деклараций разные причины изменения, а генерация own schema
могла бы уничтожить registration settings.

Создавать `CatLAV` внутри `catalog_config/settings.py` отклонено: обычный
импорт конфигурации получал бы runtime side effect.

## Связанные документы

- [Архитектура](../../ARCHITECTURE.md)
- [Настройка приложения](../application-setup.md)
- [Добавление поставщика](../adding-supplier.md)
- [Supplier configuration guide](../../SUPPLIER_CONFIG.md)
