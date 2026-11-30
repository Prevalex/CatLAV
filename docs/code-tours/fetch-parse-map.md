# Code tour: fetch → parse → map

## Точка входа

Начните с `CatLAV.fetch_and_map()` в
[`catlav/application.py`](../../catlav/application.py). Facade делает только
две вещи: получает config по supplier name и передаёт request ID общему
`fetch_and_map_response()`.

Для уже имеющегося config можно начать прямо с
[`catlav/engine.py`](../../catlav/engine.py):

```python
fetch_and_map_response(request_id, supplier_config, **fetch_kwargs)
```

## 1. Выбор семантики

`get_response_kind()` находит `requests[request_id]` и проверяет обязательный
`response_kind`. Здесь request ID перестаёт участвовать в выборе обработки:
следующие stages адресуются только по kind.

Имена независимы и оба принадлежат application. Request ID описывает, какой
transport rule выполнить, response kind — как интерпретировать полученный
результат. Engine не использует совпадение строк и не вычисляет одну
координату из другой.

Engine нормализует только непустое имя. При работе через facade допустимость
kind уже проверена `SupplierRegistry` по application vocabulary.

Если нужно выбрать request по kind, application code может вызвать
`resolve_request_id()`. Ноль или несколько совпадений без явного request ID
являются ошибкой.

## 2. Подготовка и загрузка

`fetch_response()` создаёт immutable `RequestContext` и передаёт request rule в
`_prepare_request()`:

1. проверяются `required_variables`;
2. вызывается supplier-owned `prepare_variables`;
3. placeholders заменяются рекурсивно;
4. исходный config не изменяется.

Затем `source` выбирает `_load_http()` или `_load_file()`.

- HTTP loader строит только поддержанные kwargs, вызывает synchronous
  requests-compatible client, проверяет status и декодирует body.
- File loader разрешает relative path, читает text/bytes и вызывает те же
  JSON/XML/CSV/XLSX decoders.

Результат `fetch_response()` — decoded Python value. Supplier-level error
внутри успешного body на этом уровне ещё не обязан проверяться.

## 3. Parsing

`parse_response()` сначала вызывает `_ensure_success_response()`, затем
получает `parsers[response_kind]`.

`schema["kind"]` выбирает один из текущих parser implementations:

- `"items"` извлекает dictionaries;
- `"groups"` извлекает и преобразует taxonomy rows.

Это внутренний parser kind, не `response_kind`. Один implementation может
обслуживать разные semantic kinds.

## 4. Mapping

`parse_and_map_response()` требует `mappings[response_kind]`, вызывает parser и
проверяет, что его результат состоит из dictionaries.

`map_records()`:

1. создаёт отдельный `MappingContext` из переданного `context=`;
2. делает shallow copy каждой входной записи;
3. получает converters из `ProductDescriptor.dict_view()`;
4. типизирует supplier fields в копиях;
5. вызывает target mapping functions с `(record, context)`;
6. приводит target enum keys к строкам.

Справочники передаются вызывающим кодом и не смешиваются с HTTP variables.
Один контекст используется для всех полей и записей текущего вызова. Его
формат и ограничения описаны в [mapping contract](../../SUPPLIER_CONFIG.md#mapping-context).

Инвариант: исходные supplier records не изменяются.

## Где остановиться при ошибке

- `SupplierRequestError` — `requests[request_id]`, variables, source, status,
  file I/O или decoder.
- `SupplierParseError` до mapping — error schema, JSONPath, parser shape или
  transform.
- `SupplierParseError` при mapping — отсутствующий mapping, не-dict records,
  descriptor или field conversion.
- Обычное исключение из mapping callable — конкретное business rule в
  application config.

Минимальный воспроизводимый сценарий находится в
[`examples/file_pipeline.py`](../../examples/file_pipeline.py), а контракты —
в [`tests/test_application_contract.py`](../../tests/test_application_contract.py)
и [`tests/test_file_sources.py`](../../tests/test_file_sources.py).
