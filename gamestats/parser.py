"""Чтение и валидация логов игровых событий.

Поддерживаемые форматы: JSON (массив событий) и CSV (колонки ts, player, event, match_id, value).
Формат определяется по расширению файла: .csv — CSV, всё остальное — JSON.

Каждое событие содержит:
    ts       — строка ISO-даты/времени, например "2026-12-01T10:00:00"
    player   — имя игрока
    event    — тип события: "kill", "death", "session_start", "session_end", "win", "lose"
    match_id — идентификатор матча (строка или число)

События типа "kill"/"death" могут дополнительно содержать целое поле "value".
"""

import csv
import json
from dataclasses import dataclass
from pathlib import Path

VALID_EVENTS = {"kill", "death", "session_start", "session_end", "win", "lose"}


class LogFormatError(ValueError):
    """Выбрасывается, когда лог не соответствует ожидаемому формату."""


@dataclass
class Event:
    ts: str
    player: str
    event: str
    match_id: str
    value: int = 0


def parse_event(raw: dict, index: int) -> Event:
    """Превращает словарь из лога в Event или поднимает LogFormatError."""
    if not isinstance(raw, dict):
        raise LogFormatError(f"Событие #{index}: ожидался словарь, получено {type(raw).__name__}")

    for field in ("ts", "player", "event", "match_id"):
        if field not in raw or raw[field] is None:
            raise LogFormatError(f"Событие #{index}: отсутствует обязательное поле '{field}'")

    if raw["event"] not in VALID_EVENTS:
        raise LogFormatError(f"Событие #{index}: неизвестный тип события '{raw['event']}'")

    value = raw.get("value", 0)
    if not isinstance(value, int) or isinstance(value, bool):
        raise LogFormatError(f"Событие #{index}: поле 'value' должно быть целым числом")

    return Event(
        ts=str(raw["ts"]),
        player=str(raw["player"]),
        event=str(raw["event"]),
        match_id=str(raw["match_id"]),
        value=value,
    )


def load_log(path: str) -> list[Event]:
    """Загружает лог (JSON или CSV) и возвращает список событий."""
    file = Path(path)
    if file.suffix.lower() == ".csv":
        return _load_csv(file)
    return _load_json(file)


def _load_json(path: Path) -> list[Event]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise LogFormatError("Файл лога должен содержать JSON-массив событий")
    return [parse_event(item, i) for i, item in enumerate(data)]


CSV_COLUMNS = ("ts", "player", "event", "match_id", "value")


def _load_csv(path: Path) -> list[Event]:
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise LogFormatError("CSV-файл пуст: нет строки с заголовками")
        missing = [c for c in CSV_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise LogFormatError(f"CSV: отсутствуют колонки: {', '.join(missing)}")
        events = []
        for i, row in enumerate(reader):
            if None in row:
                raise LogFormatError(f"Строка #{i + 2}: лишние колонки в CSV")
            raw = dict(row)
            raw["value"] = int(row["value"]) if row.get("value") not in (None, "") else 0
            events.append(parse_event(raw, i))
        return events
