# ADR-0003: общие decoders для HTTP и file sources

- Статус: Accepted
- Дата фиксации: 2026-07-29

## Контекст

Для разработки и эксплуатации один supplier response приходится получать как
из сети, так и из локального файла: выгруженный прайс, sample, диагностический
dump или offline replay. Разные decoding paths быстро расходятся по encoding,
CSV options, XML/JSON interpretation и XLSX semantics.

## Решение

`source` отвечает только за чтение bytes/text из HTTP или файла.
`response_format` независимо выбирает общий decoder: JSON, XML, text, bytes,
CSV либо XLSX.

HTTP response и file content должны приводиться к одинаковому decoded Python
представлению до parsing. File-specific open/load options остаются в request
rule; parser и mapping не знают происхождения данных.

## Последствия

Положительные:

- sample и replay проходят тот же parser/mapping, что online response;
- decoding можно тестировать без supplier endpoint;
- переход поставщика с HTTP-файла на локальную выгрузку не меняет следующие
  стадии pipeline.

Ограничения:

- replay корректен только при сохранении того же decoded shape;
- XLSX требует optional dependency `openpyxl`;
- source-specific ошибки оборачиваются одним `SupplierRequestError`, поэтому
  деталь следует искать в исходной причине и supplier/request context.

## Рассмотренные варианты

Отдельные file parser-ы отклонены: они дублировали бы JSON/XML/CSV/XLSX
decoding и создавали второй pipeline.

Всегда сохранять только raw body отклонено: для parsing/mapping debugging
полезен также готовый decoded artifact.

## Связанные документы

- [Конфигурация file sources](../configuration.md)
- [Отладка и replay](../debugging.md)
- [Offline file example](../../examples/file_pipeline.py)

