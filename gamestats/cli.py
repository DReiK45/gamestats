"""Командный интерфейс: python -m gamestats <файл_лога> [--top N] [--report ПУТЬ]"""

import argparse
import sys

from gamestats.parser import LogFormatError, load_log
from gamestats.report import save_report
from gamestats.stats import average_session_seconds, top_players_by_kills, winrate_by_player


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gamestats", description="Метрики по логам игровых сессий")
    parser.add_argument("log", help="путь к JSON- или CSV-файлу с событиями матча")
    parser.add_argument("--top", type=int, default=5, help="сколько игроков показать в топе")
    parser.add_argument("--report", help="путь для сохранения отчёта в Markdown")
    args = parser.parse_args(argv)

    try:
        events = load_log(args.log)
    except FileNotFoundError:
        print(f"Ошибка: файл '{args.log}' не найден", file=sys.stderr)
        return 1
    except LogFormatError as err:
        print(f"Ошибка формата: {err}", file=sys.stderr)
        return 2

    print("== Топ игроков по убийствам ==")
    for player, kills in top_players_by_kills(events, args.top):
        print(f"  {player}: {kills}")

    print("== Винрейт ==")
    for player, rate in sorted(winrate_by_player(events).items(), key=lambda x: -x[1]):
        print(f"  {player}: {rate:.0%}")

    avg = average_session_seconds(events)
    if avg is not None:
        print(f"== Средняя длительность сессии: {avg / 60:.1f} мин ==")

    if args.report:
        save_report(args.report, events, args.top)
        print(f"== Отчёт сохранён: {args.report} ==")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
