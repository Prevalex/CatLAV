# Документация CatLAV

Этот файл — единая точка входа в подробную документацию. `README.md` оставлен
коротким: установка, первый вызов и ссылки. Каждый подробный факт должен иметь
один канонический документ из списка ниже.

## Быстрый маршрут

Если вы впервые открыли проект:

1. [Карта проекта](../PROJECT_MAP.md) — границы, компоненты и точки входа.
2. [Глоссарий](glossary.md) — точные значения терминов.
3. [Поток данных](data-flow.md) — путь от request rule до результата.
4. [Архитектура](../ARCHITECTURE.md) — граница CatLAV и внешних приложений.
5. [Архитектурные решения](decisions/README.md) — почему выбраны действующие
   границы и pipeline.

## Практические задачи

| Задача | Канонический документ |
| --- | --- |
| Установить библиотеку и сделать первый вызов | [README](../README.md) |
| С нуля описать own-каталог и своих поставщиков | [Supplier configuration guide](../SUPPLIER_CONFIG.md) |
| Создать own/supplier заготовки через установленный CLI | [Добавление поставщика](adding-supplier.md#порядок-работы) |
| Описать HTTP- или file-запрос | [Конфигурация](configuration.md) |
| Различить request ID и response kind | [Глоссарий](glossary.md#request-id-и-response-kind) |
| Настроить parser и mapping | [Конфигурация](configuration.md) |
| Объявить application response kinds | [Composition приложения](application-setup.md) |
| Зарегистрировать config packages в приложении | [Composition приложения](application-setup.md) |
| Передать credentials | [Composition приложения](application-setup.md) |
| Добавить нового поставщика | [Добавление поставщика](adding-supplier.md) |
| Сохранить ответ и воспроизвести его без сети | [Отладка и replay](debugging.md) |
| Понять исключение или выбрать первую проверку | [Отладка и replay](debugging.md) |
| Найти нужную функцию или файл | [Карта проекта](../PROJECT_MAP.md) |
| Проследить сценарий по реальному коду | [Code tours](code-tours/README.md) |
| Запустить минимальный сценарий без сети | [Исполняемые examples](../examples/README.md) |

## Закрепление архитектуры

Архитектурные решения фиксируют мотивы и последствия, code tours связывают
документы с фактическими функциями, а examples проверяются тестами:

- [ADR](decisions/README.md);
- [code tours](code-tours/README.md);
- [offline examples](../examples/README.md);
- контрактные docstring находятся непосредственно у public classes/functions,
  перечисленных в `catlav.__all__`, а также у schema/converter building blocks;
- наличие docstring и исполнимость examples закреплены
  [`tests/test_documented_contracts.py`](../tests/test_documented_contracts.py)
  и [`tests/test_examples.py`](../tests/test_examples.py).
- application-specific configs, smoke tests и business rules проверяются в
  отдельном репозитории [CatApp](https://github.com/Prevalex/CatApp).
