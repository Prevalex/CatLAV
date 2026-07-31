# Code tour: регистрация supplier configs

## Точка входа

Временное приложение объявляет settings в
[`application/catalog_config/settings.py`](../../application/catalog_config/settings.py):

```python
catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_packages=("application.catalog_config.suppliers",),
)
```

Единственный facade создаётся в
[`application/runtime.py`](../../application/runtime.py):

```python
catlav = CatLAV(catlav_settings)
```

Создание facade выполняет import-based регистрацию, но не обращается к
supplier endpoints.

## 1. Settings

`CatLAVSettings` в
[`catlav/application.py`](../../catlav/application.py) хранит:

- application-owned vocabulary `response_kinds`;
- parent packages для discovery непосредственных child packages;
- точные module names для явной регистрации.

`create_registry()` обрабатывает packages, затем modules, в указанном
приложением порядке.

## 2. Registry

`create_registry()` передаёт vocabulary в `SupplierRegistry`, затем
обрабатывает packages и modules.

`SupplierRegistry` в
[`catlav/registry.py`](../../catlav/registry.py) является `Mapping`, поэтому
application code читает configs как обычный словарь, но меняет registry только
через register methods.

`register_package()`:

1. импортирует только явно названный package;
2. перечисляет непосредственные child modules;
3. игнорирует не-package children;
4. импортирует child packages;
5. регистрирует только те, где есть `supplier_config`.

Discovery не рекурсивный и не сканирует весь filesystem.

`register_module()` требует прямой export `supplier_config`.
`register()` проверяет mapping и непустое имя, нормализует имя в lowercase,
запрещает duplicate и проверяет все request/parser/mapping kinds по
application vocabulary.

Vocabulary относится только к response kinds. Request IDs остаются
application-owned ключами конкретных transport rules и не обязаны совпадать с
kind, указанным внутри правила.

## 3. Facade lookup

`CatLAV.config()` делегирует `SupplierRegistry.__getitem__()`. Неизвестное имя
даёт `SupplierNotFoundError` с перечислением доступных suppliers.

Остальные facade methods каждый раз получают config из registry и вызывают
engine. Registry не кэширует responses и не хранит credentials.

## Где остановиться при ошибке

- `SupplierConfigError` при startup — неверный dotted name, module без export,
  не-package, package без config children либо undeclared response kind.
- `DuplicateSupplierError` — два sources объявили одно normalized name.
- `SupplierNotFoundError` при вызове — supplier не зарегистрирован либо имя
  выбрано приложением неверно.

Контракт registration проверяется в
[`tests/test_application_contract.py`](../../tests/test_application_contract.py).
Практическая настройка описана в
[`docs/application-setup.md`](../application-setup.md).
