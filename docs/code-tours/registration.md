# Code tour: settings → registry → facade

## 1. Application settings

Приложение создаёт `CatLAVSettings` с собственным response vocabulary и
dotted import sources. Это обычные данные; I/O на этом шаге нет.

## 2. Создание facade

[`CatLAV.__init__`](../../catlav/application.py) принимает settings и вызывает
`settings.create_registry()`. Альтернативно приложение может передать уже
созданный `SupplierRegistry`.

Facade хранит registry и делегирует ему config lookup. Supplier-specific
branches в facade отсутствуют.

## 3. Создание registry

`CatLAVSettings.create_registry()` создаёт
[`SupplierRegistry`](../../catlav/registry.py) с application-owned
`response_kinds`, затем последовательно регистрирует `supplier_packages` и
`supplier_modules`.

`register_module()` импортирует точный module и читает `supplier_config`.
`register_package()` импортирует непосредственные child packages. Оба пути
приходят в `register()`.

## 4. Startup validation

`SupplierRegistry.register()` нормализует supplier name, запрещает дубликат и
проверяет:

- `requests[*].response_kind`;
- keys секции `parsers`;
- keys секции `mappings`.

Каждый kind должен входить в vocabulary registry. Поэтому config typo
обнаруживается до supplier I/O.

## 5. Runtime lookup

`CatLAV.config(name)` получает validated config из registry. Методы `fetch`,
`parse` и `map` затем делегируют общему engine; request ID и response kind
остаются независимыми application-owned именами.

Generic contracts закреплены в
[`tests/test_application_contract.py`](../../tests/test_application_contract.py).
Конкретное приложение должно иметь собственные registration tests.
