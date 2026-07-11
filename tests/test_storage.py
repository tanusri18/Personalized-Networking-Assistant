import json
from pathlib import Path

from backend.storage import HistoryStorage


def test_history_storage_add_and_list(tmp_path):
    path = tmp_path / "history.json"
    storage = HistoryStorage(filename=path)
    assert path.exists()
    entry = storage.add_entry(
        description="AI event",
        interests=["networking"],
        suggestions=["Ask about AI in cities."],
    )
    assert entry["id"] == 1
    assert entry["description"] == "AI event"
    assert storage.list_entries()[0]["id"] == 1


def test_history_storage_update_feedback(tmp_path):
    path = tmp_path / "history.json"
    storage = HistoryStorage(filename=path)
    storage.add_entry("Test event", ["interest"], ["First suggestion"])
    updated = storage.update_feedback(1, "up")
    assert updated is not None
    assert updated["feedback"] == "up"
    loaded = json.loads(path.read_text())
    assert loaded[0]["feedback"] == "up"
