import pytest
from unittest.mock import AsyncMock

@pytest.fixture
def default_settings():
    return {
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

@pytest.fixture
def mock_broadcast():
    return AsyncMock()
