# Code tour: diagnostic dumps и offline replay

## 1. Подключение wrapper

`DumpingClient` находится в
[`catlav/dumping.py`](../../catlav/dumping.py). Приложение создаёт его с path,
prefix и masking policy, затем передаёт объект в `fetch_response(client=...)`.

Если wrapped client отсутствует, wrapper создаёт собственную
`requests.Session`. Внешний client он не закрывает.

## 2. Запись request и raw response

Engine вызывает `DumpingClient.request()` как обычный requests-compatible
client.

Перед сетевым вызовом `_begin_capture()`:

1. создаёт target directory;
2. проверяет overwrite policy;
3. очищает artifacts прежнего capture с тем же prefix.

Затем записывается prepared request. После вызова wrapped client сохраняются
sent request, raw `response.content` и response metadata.

HTTP status по-прежнему проверяет engine после возврата wrapper. Поэтому raw
body доступен и для error status, если wrapped client успел вернуть response.

## 3. Запись decoded value

После decoding `_load_http()` проверяет наличие `record_decoded()` у client.
Для `DumpingClient` это создаёт:

- `.decoded.json` для structured values;
- `.decoded.txt` для `str`;
- `.decoded.bin` для `bytes`.

Metadata дополняется supplier name, request ID и обоими formats.

Masking применяется отдельно к request, raw body, metadata и decoded value.
Он не отменяет правило: dump directory считается содержащим секреты.

## 4. Replay

Replay не имеет специального engine branch. Новый request rule задаёт:

```python
from application.catalog_config.response_kinds import ResponseKind


replay_rule = {
    "response_kind": ResponseKind.catalog,
    "source": "file",
    "path": decoded_path,
    "response_format": "json",
}
```

Application может зарегистрировать это правило под любым request ID, например
`"saved_price"`. Его имя независимо от `ResponseKind.catalog`: изменился
transport, но семантика данных и адрес parser/mapping остались прежними.

Дальше `fetch_and_map_response()` использует прежние parser и mapping. Это
доказывает, что online и offline paths сходятся на decoded value.

Для ошибки decoder следует replay-ить raw `.dmp` с исходным
`response_format`. Для ошибки parser/mapping удобнее `.decoded.*`.

Полный запускаемый сценарий:
[`examples/dumping_replay.py`](../../examples/dumping_replay.py).
Контракт artifacts:
[`tests/test_dumping_client.py`](../../tests/test_dumping_client.py).
