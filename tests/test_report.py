import json

from gamestats.parser import load_log
from gamestats.report import build_report


def test_report_contains_sections(tmp_path):
    log = [{"ts": "t", "player": "alice", "event": "kill", "match_id": 1, "value": 1},
           {"ts": "t", "player": "alice", "event": "win", "match_id": 1}]
    p = tmp_path / "log.json"
    p.write_text(json.dumps(log), encoding="utf-8")
    report = build_report(load_log(str(p)))
    assert report.startswith("# Отчёт по игровым сессиям")
    assert "## Топ игроков по убийствам" in report
    assert "alice" in report
