from gamestats.parser import Event
from gamestats.stats import average_session_seconds, top_players_by_kills, winrate_by_player


def make(player, event, value=0, match_id="m1"):
    return Event(ts="2026-12-01T10:00:00", player=player, event=event, match_id=match_id, value=value)


def test_top_players_by_kills():
    events = [make("alice", "kill"), make("alice", "kill"), make("bob", "kill"), make("alice", "death")]
    assert top_players_by_kills(events, 2) == [("alice", 2), ("bob", 1)]


def test_winrate():
    events = [make("alice", "win"), make("alice", "lose"), make("bob", "win"), make("carl", "kill")]
    rates = winrate_by_player(events)
    assert rates == {"alice": 0.5, "bob": 1.0}


def test_average_session_seconds():
    events = [
        Event(ts="2026-12-01T10:00:00", player="a", event="session_start", match_id="m1"),
        Event(ts="2026-12-01T10:00:30", player="a", event="session_end", match_id="m1"),
        Event(ts="2026-12-01T11:00:00", player="b", event="session_start", match_id="m2"),
        Event(ts="2026-12-01T11:01:00", player="b", event="session_end", match_id="m2"),
    ]
    assert average_session_seconds(events) == 45.0


def test_average_session_ignores_unclosed():
    events = [make("a", "session_start"), make("a", "kill")]
    assert average_session_seconds(events) is None
