import json

import pytest

from gamestats.parser import Event, LogFormatError, load_log, parse_event


def test_parse_event_full():
    e = parse_event({"ts": "2026-12-01T10:00:00", "player": "maxium", "event": "kill", "match_id": 1, "value": 2}, 0)
    assert e == Event(ts="2026-12-01T10:00:00", player="maxium", event="kill", match_id="1", value=2)


def test_parse_event_missing_field():
    with pytest.raises(LogFormatError):
        parse_event({"player": "maxium", "event": "kill", "match_id": 1}, 0)


def test_parse_event_unknown_type():
    with pytest.raises(LogFormatError):
        parse_event({"ts": "t", "player": "a", "event": "explosion", "match_id": 1}, 0)


def test_parse_event_value_must_be_int():
    with pytest.raises(LogFormatError):
        parse_event({"ts": "t", "player": "a", "event": "kill", "match_id": 1, "value": "много"}, 0)


def test_load_log(tmp_path):
    log = [{"ts": "t", "player": "a", "event": "kill", "match_id": 1, "value": 1}]
    p = tmp_path / "log.json"
    p.write_text(json.dumps(log), encoding="utf-8")
    assert len(load_log(str(p))) == 1


def test_load_log_rejects_dict(tmp_path):
    p = tmp_path / "log.json"
    p.write_text(json.dumps({"events": []}), encoding="utf-8")
    with pytest.raises(LogFormatError):
        load_log(str(p))


def test_load_log_csv(tmp_path):
    p = tmp_path / "log.csv"
    p.write_text("ts,player,event,match_id,value\nt1,alice,kill,m1,2\nt2,alice,win,m1,\n", encoding="utf-8")
    events = load_log(str(p))
    assert len(events) == 2
    assert events[0].value == 2
    assert events[1].value == 0


def test_load_log_csv_missing_column(tmp_path):
    p = tmp_path / "log.csv"
    p.write_text("ts,player,event\nt1,alice,kill\n", encoding="utf-8")
    with pytest.raises(LogFormatError):
        load_log(str(p))
