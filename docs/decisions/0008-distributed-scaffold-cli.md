# ADR-0008: distributed scaffold CLI outside runtime API

- Status: Accepted
- Date: 2026-08-12

## Context

Создание own schema и supplier packages — полезная часть обычного внедрения
CatLAV, а не только разработки самого репозитория. Прежняя реализация жила в
`tools/config_scaffold.py`; `tools/` исключён из wheel, поэтому после установки
с PyPI команда была недоступна.

Scaffold при supplier generation принимает dotted `--own-module`. Это имя
нужно не только для чтения фактических members `OwnKey`, но и для генерации
стабильного Python import в `mapping.py`. Поэтому замена module name только на
filesystem path не устраняет import contract.

При этом authoring-time импорт application code не должен размывать главный
runtime-инвариант: пакет `catlav` не знает own schema и не импортирует
`application`.

## Decision

Один distribution `catlav` устанавливает два независимых Python packages:

- `catlav` — runtime library;
- `catlav_scaffold` — authoring CLI.

Основная console command — `catlav-scaffold`; равнозначный entry point —
`python -m catlav_scaffold`. `tools/config_scaffold.py` остаётся тонкой
source-tree compatibility wrapper и не содержит канонической реализации.

`catlav_scaffold` не экспортируется из `catlav.__init__`, а `catlav` его не
импортирует. Во время generation scaffold динамически импортирует только
module, явно переданный через `--own-module`. Соседние либо явно названные
application vocabulary module names сохраняются в generated imports и
проверяются при последующем импорте supplier config. Application config
modules должны быть доступны текущему Python environment и не выполнять
runtime composition, credential loading или supplier I/O при импорте.

Для проекта с обычной root package layout достаточно запустить CLI из корня
проекта. Для `src/` layout приложение сначала устанавливается в environment,
обычно `python -m pip install -e .`; после этого dotted module импортируется
так же, как при штатном запуске приложения.

## Consequences

- Scaffold доступен после обычной установки CatLAV с PyPI.
- Runtime imports и публичный API `catlav` не меняются.
- Packaging tests должны проверять console entry point, module entry point и
  отсутствие неявного импорта `catlav_scaffold` из `catlav`.
- Автор приложения отвечает за importability и import safety собственного
  config package.
- Отдельный distribution для CLI можно выделить позже, если появятся
  независимые release cadence или тяжёлые authoring dependencies; сейчас это
  добавило бы лишнюю установочную сущность без практической пользы.

## Rejected alternatives

- Поместить CLI внутрь `catlav`: смешивает runtime и authoring namespaces и
  делает границу менее очевидной.
- Оставить реализацию только в `tools/`: installed users не получают утилиту.
- Сразу создать отдельный PyPI distribution: преждевременная операционная
  сложность для небольшого CLI без дополнительных dependencies.
- Принимать только путь к own schema: generated config всё равно должен знать
  importable module identity, а загрузка произвольного файла обходит обычные
  правила Python package layout.
