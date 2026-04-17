import copy
import json
from pathlib import Path

SETTINGS_PATH = Path(__file__).parent / "config" / "settings.json"

DEFAULTS = {
    "session": {
        "photos_per_session": 4,
        "countdown_duration": 3,
        "review_mode": "manual",
        "auto_advance_time": 10,
        "idle_timeout": 30
    },
    "camera": {
        "active_camera": "camera1",
        "iso": "auto",
        "shutter_speed": "auto",
        "aperture": "auto",
        "live_view_quality": "medium"
    },
    "processing": {
        "frame_overlay": None,
        "output_formats": ["4r", "gif"],
        "gif_frame_delay": 0.5,
        "strip_layout": "vertical"
    },
    "printing": {
        "printer_name": None,
        "print_size": "4r",
        "copies": 1,
        "auto_print": True
    },
    "delivery": {
        "qr_enabled": True,
        "local_server_port": 8080,
        "cloud_sync_enabled": False,
        "cloud_provider": "s3",
        "cloud_credentials": {}
    },
    "branding": {
        "event_name": "",
        "attract_message": "Tap to Start",
        "custom_logo": None,
        "admin_pin": "1234"
    }
}


def load() -> dict:
    if not SETTINGS_PATH.exists():
        result = copy.deepcopy(DEFAULTS)
        save(result)
        return result
    try:
        with SETTINGS_PATH.open() as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError(f"Expected a JSON object, got {type(data).__name__}")
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"WARNING: Could not read {SETTINGS_PATH}: {exc}. Using defaults.")
        return copy.deepcopy(DEFAULTS)
    return merge(DEFAULTS, data)


def save(data: dict) -> None:
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SETTINGS_PATH.open("w") as f:
        json.dump(data, f, indent=2)


def merge(base: dict, override: dict) -> dict:
    result = {}
    for key, value in base.items():
        result[key] = copy.deepcopy(value) if isinstance(value, dict) else value
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result
