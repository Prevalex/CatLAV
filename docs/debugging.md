# Отладка и offline replay

Главная цель диагностики CatLAV — разделить проблемы transport, decoding,
parsing и mapping. Полный порядок стадий и таблица исключений находятся в
[data-flow.md](data-flow.md).

Для чтения реализации используйте
[code tour dumps/replay](code-tours/dumps-and-replay.md), а для запуска без
сети — [`examples/dumping_replay.py`](../examples/dumping_replay.py).

## С чего начинать

Выберите самый ранний API level, на котором проявляется ошибка:

```python
raw_data = catlav.fetch("demo", "daily_catalog", variables=secrets)
parsed = catlav.fetch_and_parse("demo", "daily_catalog", variables=secrets)
mapped = catlav.fetch_and_map("demo", "daily_catalog", variables=secrets)
```

Во всех трёх вызовах `daily_catalog` — request ID supplier config. Request
rule может объявлять для него response kind `catalog`; fetch API всё равно
выбирает request по ID, а не по kind.

- Не работает `fetch` — проверяйте request rule, variables, HTTP/file source,
  status и `response_format`.
- `fetch` работает, а `fetch_and_parse` нет — проверяйте supplier-level error,
  JSONPath и parser transform.
- Parsing работает, mapping нет — проверяйте descriptor, типы source fields и
  mapping functions.

В CatLAV 0.2 field mapping получает `(record, context)`. `TypeError` о числе
аргументов обычно означает старое одноаргументное правило. При `KeyError` на
имени справочника проверьте переданный `context=`: ресурсы не загружаются и не
сохраняются между вызовами автоматически. При отсутствии ID внутри справочника
проверяйте его нормализацию и данные товара.

Для supplier error в transport-only ответе используйте
`validate_response()` явно.

## Diagnostic dumps

`DumpingClient` оборачивает requests-compatible synchronous client и сохраняет
подготовленный request, необработанное тело HTTP-ответа, metadata и decoded
значение CatLAV:

```python
from pathlib import Path

import requests

from catlav import DumpingClient, fetch_response


variables = {
    "mti_id": "...",
    "mti_key": "...",
    "mti_catalog_url": "...",
}

with requests.Session() as session:
    client = DumpingClient(
        Path("dumps"),
        "mti.catalog",
        client=session,
        mask=True,
        secrets=variables,
    )
    data = fetch_response(
        "catalog",
        supplier_config,
        variables=variables,
        client=client,
    )
```

Результат:

```text
dumps/
├── mti.catalog.rq.json
├── mti.catalog.dmp
├── mti.catalog.response.json
└── mti.catalog.decoded.json
```

- `.rq.json` содержит method, URL, headers, params, body и timeout,
  подготовленные CatLAV. Если response предоставляет отправленный request,
  секция `sent` также содержит фактические URL, headers, cookies и body.
- `.dmp` содержит response body до CatLAV decoding.
- `.response.json` содержит status, URL, headers, encoding и replay metadata.
- `.decoded.json`, `.decoded.txt` или `.decoded.bin` содержит значение,
  возвращённое decoder-ом.

Если wrapped client не задан, `DumpingClient` создаёт собственную
`requests.Session` и закрывает её как context manager:

```python
with DumpingClient(
    Path("dumps"),
    "mti.catalog",
    mask=True,
    secrets=variables,
) as client:
    data = fetch_response(
        "catalog",
        supplier_config,
        variables=variables,
        client=client,
    )
```

Файлы того же prefix по умолчанию заменяются. `overwrite=False` заставляет
завершиться ошибкой до HTTP-запроса, если конфликт уже существует.

## Masking

Masking включён по умолчанию. Типовые credential и cookie fields заменяются
на `"***"`. Значения из `secrets` также удаляются из строк, URL, request body,
raw text response и decoded files:

```python
client = DumpingClient(
    Path("dumps"),
    "mti.catalog",
    mask=True,
    secrets=variables,
)
```

Для точной немодифицированной копии можно явно передать `mask=False`, но такой
дамп требует особенно осторожного хранения.

Masking — страховочная мера, а не доказательство отсутствия произвольного
supplier-specific секрета. Diagnostic directories нельзя коммитить. Репозиторий
игнорирует каталоги с именем `dumps`, но перед публикацией файлы всё равно
нужно проверять вручную.

## Offline replay

Decoded JSON можно снова подать в pipeline без HTTP:

```python
from pathlib import Path


REPLAY_REQUESTS = {
    "catalog_replay": {
        "response_kind": "catalog",
        "source": "file",
        "path": Path("dumps/mti.catalog.decoded.json"),
        "response_format": "json",
    },
}
```

Используйте те же `parsers` и `mappings`, что в online config, заменив только
`requests` на `REPLAY_REQUESTS`. Raw `.dmp` тоже можно читать как file source с
исходным `response_format`, например `xml`.

Здесь `"catalog_replay"` — новый request ID, а `"catalog"` — сохранённый
response kind. Разные имена подчёркивают, что replay меняет способ получения
данных, но не их семантику.

Инвариант replay: decoder output должен быть тем же типом и структурой, что и
при online request. Поэтому `.decoded.json` удобнее для поиска ошибок parsing
и mapping, а `.dmp` — для проверки самого decoder.

## Уровни проверок

Быстрые локальные проверки:

```powershell
python -m pytest
```

Library change перед завершением требует полного `pytest`. Unit tests не
должны обращаться к реальным supplier endpoints: для HTTP используется fake
client или offline replay.

Статические проверки проекта:

```powershell
python -m ruff check catlav catlav_scaffold tests tools examples --select E9,F
python -m mypy catlav catlav_scaffold examples tests\test_file_sources.py tests\test_dumping_client.py tests\test_examples.py tests\test_documented_contracts.py --ignore-missing-imports --explicit-package-bases
python -m compileall -q catlav catlav_scaffold tests tools examples
git diff --check
```

Application-specific offline smoke, web smoke и credentials policy находятся
в репозитории приложения. Реальный web smoke не является обычной unit
проверкой и запускается только осознанно.
