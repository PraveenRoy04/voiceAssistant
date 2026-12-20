import datetime as dt

from voice_assistant import handle_command, strip_wake_word


def test_wake_word_required():
    assert strip_wake_word("play some music") is None
    assert strip_wake_word("Partner play some music") == "play some music"


def test_play_calls_player():
    played = []
    reply = handle_command("play lofi beats", play=played.append)
    assert played == ["lofi beats"]
    assert reply == "Playing lofi beats"


def test_time_uses_clock():
    reply = handle_command("time", now=lambda: dt.datetime(2026, 1, 1, 15, 5))
    assert reply == "Current time is 03:05 PM"


def test_search_uses_search_function():
    assert handle_command("search python", search=lambda t: f"About {t}") == "About python"


def test_joke_and_unknown():
    assert handle_command("tell me a joke", joke=lambda: "ha") == "ha"
    assert "didn't catch" in handle_command("dance")
