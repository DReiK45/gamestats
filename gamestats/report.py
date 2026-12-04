"""Сборка отчёта в Markdown и сохранение в файл."""

from pathlib import Path

from gamestats.parser import Event
from gamestats.stats import average_session_seconds, top_players_by_kills, winrate_by_player


def build_report(events: list[Event], top_n: int = 5) -> str:
    """Собирает текст отчёта в формате Markdown."""
    lines = ["# Отчёт по игровым сессиям", "", "## Топ игроков по убийствам", ""]
    top = top_players_by_kills(events, top_n)
    if top:
        lines += [f"- **{player}**: {kills}" for player, kills in top]
    else:
        lines.append("- данных нет")

    lines += ["", "## Винрейт", ""]
    rates = winrate_by_player(events)
    if rates:
        for player, rate in sorted(rates.items(), key=lambda x: -x[1]):
            lines.append(f"- {player}: {rate:.0%}")
    else:
        lines.append("- данных нет")

    avg = average_session_seconds(events)
    lines += ["", "## Длительность сессий", ""]
    lines.append(f"- средняя длительность: {avg / 60:.1f} мин" if avg is not None else "- сессии не найдены")
    return "\n".join(lines)


def save_report(path: str, events: list[Event], top_n: int = 5) -> str:
    """Записывает отчёт в файл и возвращает путь."""
    Path(path).write_text(build_report(events, top_n), encoding="utf-8")
    return path
