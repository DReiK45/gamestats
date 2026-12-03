"""Чтение и валидация логов игровых событий.

Поддерживаемый формат: JSON-массив событий. Каждое событие содержит:
    ts       — строка ISO-даты/времени, например "2026-12-01T10:00:00"
    player   — имя игрока
    event    — тип события: "kill", "death", "session_start", "session_end", "win", "lose"
    match_id — идентификатор матча (строка или число)

События типа "kill"/"death" могут дополнительно содержать целое поле "value".
События типа "win"/"lose" — например, финал матча; value не используется.
"""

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
        if field not in raw:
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
    """Загружает лог из JSON-файла и возвращает список событий."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise LogFormatError("Файл лога должен содержать JSON-массив событий")
    return [parse_event(item, i) for i, item in enumerate(data)]
