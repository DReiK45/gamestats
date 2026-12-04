"""Агрегация метрик по списку событий."""

from collections import Counter, defaultdict
from datetime import datetime

from gamestats.parser import Event


def top_players_by_kills(events: list[Event], n: int = 5) -> list[tuple[str, int]]:
    """Топ-n игроков по количеству убийств."""
    kills = Counter(e.player for e in events if e.event == "kill")
    return kills.most_common(n)


def winrate_by_player(events: list[Event]) -> dict[str, float]:
    """Доля побед каждого игрока по финальным событиям win/lose.

    Игроки без финальных событий в словарь не попадают.
    """
    totals: Counter = Counter()
    wins: Counter = Counter()
    for e in events:
        if e.event == "win":
            totals[e.player] += 1
            wins[e.player] += 1
        elif e.event == "lose":
            totals[e.player] += 1
    return {p: wins[p] / totals[p] for p in totals}


def average_session_seconds(events: list[Event]) -> float | None:
    """Средняя длительность сессии в секундах.

    Сессия = пара session_start ... session_end у одного игрока.
    Незакрытые сессии игнорируются.
    """
    starts: dict[tuple[str, str], str] = defaultdict(dict)  # match_id -> player -> ts
    durations: list[float] = []
    for e in events:
        key = starts[e.match_id]
        if e.event == "session_start":
            key[e.player] = e.ts
        elif e.event == "session_end" and e.player in key:
            t0 = datetime.fromisoformat(key.pop(e.player))
            t1 = datetime.fromisoformat(e.ts)
            durations.append((t1 - t0).total_seconds())
    return sum(durations) / len(durations) if durations else None


def compare_cohorts(events: list[Event], cohort_a, cohort_b) -> tuple[float | None, float | None]:
    """Сравнивает винрейт двух когорт матчей (простейший A/B).

    cohort_a и cohort_b — коллекции идентификаторов матчей.
    Винрейт когорты: доля событий "win" среди финальных (win/lose) её матчей.
    Если финальных событий нет, возвращает None для этой когорты.
    """
    cohort_a, cohort_b = set(cohort_a), set(cohort_b)

    def winrate(match_ids: set) -> float | None:
        wins = sum(1 for e in events if e.match_id in match_ids and e.event == "win")
        finals = sum(1 for e in events if e.match_id in match_ids and e.event in ("win", "lose"))
        return wins / finals if finals else None

    return winrate(cohort_a), winrate(cohort_b)
