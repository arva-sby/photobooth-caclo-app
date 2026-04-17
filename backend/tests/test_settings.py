import json
import pytest
from pathlib import Path
from unittest.mock import patch


def test_load_creates_defaults_when_file_missing(tmp_path):
    import settings
    fake_path = tmp_path / "config" / "settings.json"
    with patch.object(settings, "SETTINGS_PATH", fake_path):
        result = settings.load()
    assert result["session"]["photos_per_session"] == 4
    assert result["branding"]["admin_pin"] == "1234"
    assert fake_path.exists()


def test_load_reads_existing_file(tmp_path):
    import settings
    fake_path = tmp_path / "config" / "settings.json"
    fake_path.parent.mkdir(parents=True)
    fake_path.write_text(json.dumps({
        "session": {"photos_per_session": 2},
        "branding": {"admin_pin": "9999"}
    }))
    with patch.object(settings, "SETTINGS_PATH", fake_path):
        result = settings.load()
    assert result["session"]["photos_per_session"] == 2
    assert result["branding"]["admin_pin"] == "9999"
    assert result["session"]["countdown_duration"] == 3
    assert result["branding"]["attract_message"] == "Tap to Start"


def test_load_merges_missing_keys_with_defaults(tmp_path):
    import settings
    fake_path = tmp_path / "config" / "settings.json"
    fake_path.parent.mkdir(parents=True)
    fake_path.write_text(json.dumps({"session": {"countdown_duration": 5}}))
    with patch.object(settings, "SETTINGS_PATH", fake_path):
        result = settings.load()
    assert result["session"]["photos_per_session"] == 4
    assert result["session"]["countdown_duration"] == 5


def test_save_writes_json(tmp_path):
    import settings
    fake_path = tmp_path / "config" / "settings.json"
    data = {"session": {"photos_per_session": 3}}
    with patch.object(settings, "SETTINGS_PATH", fake_path):
        settings.save(data)
    written = json.loads(fake_path.read_text())
    assert written["session"]["photos_per_session"] == 3


def test_save_creates_missing_parent_directories(tmp_path):
    import settings
    deep_path = tmp_path / "a" / "b" / "c" / "settings.json"
    with patch.object(settings, "SETTINGS_PATH", deep_path):
        settings.save({"session": {}})
    assert deep_path.exists()
