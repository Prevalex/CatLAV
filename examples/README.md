# Исполняемые examples

Все примеры работают offline, используют только public API и запускаются из
корня репозитория:

```powershell
python -m examples.file_pipeline
python -m examples.fake_http_pipeline
python -m examples.dumping_replay
```

- `file_pipeline` создаёт временный JSON, декодирует его, парсит supplier
  records, выполняет type conversion и mapping.
- `fake_http_pipeline` показывает requests-compatible fake client и проверяет
  сформированные method, URL, params и timeout без сетевого запроса.
- `dumping_replay` записывает fake HTTP response через `DumpingClient`, затем
  подаёт `.decoded.json` в тот же parser/mapping как file source.

Общая application-owned sample schema находится в `catalog_model.py`.
Field mappings в ней имеют контракт `(record, context)`; `context=` отделён
от transport variables. Правила контекста:
[Mapping context](../SUPPLIER_CONFIG.md#mapping-context).
Там же example объявляет собственный `ResponseKind`; библиотека не
предоставляет фиксированный enum.
Request IDs в примерах также принадлежат example application и именуются
отдельно от `ResponseKind`: первое имя выбирает transport rule, второе —
parser/mapping семантику результата.
Примеры закреплены тестами в `tests/test_examples.py`; изменение public
контракта, которое ломает пример, должно обновлять оба файла осознанно.
