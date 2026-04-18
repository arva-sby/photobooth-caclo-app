import pytest
import httpx
from unittest.mock import AsyncMock, patch, MagicMock
from camera_manager import CameraManager


@pytest.fixture
async def manager():
    async with CameraManager(base_url="http://localhost:5513") as cam:
        yield cam


async def test_list_cameras_returns_camera_list(manager):
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = [
        {"name": "camera1", "connected": True},
        {"name": "camera2", "connected": False}
    ]
    with patch.object(manager._client, "get", new=AsyncMock(return_value=mock_response)):
        result = await manager.list_cameras()
    assert len(result) == 2
    assert result[0]["name"] == "camera1"


async def test_capture_returns_filename(manager):
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"filename": "sessions/abc/shot1.jpg"}
    with patch.object(manager._client, "get", new=AsyncMock(return_value=mock_response)):
        filename = await manager.capture("camera1", "sessions/abc/shot1.jpg")
    assert filename == "sessions/abc/shot1.jpg"


async def test_live_view_url_returns_correct_url(manager):
    url = await manager.live_view_url("camera1")
    assert url == "http://localhost:5513/api/cameras/camera1/liveview"


async def test_close_closes_http_client(manager):
    with patch.object(manager._client, "aclose", new=AsyncMock()) as mock_close:
        await manager.close()
    mock_close.assert_called_once()


async def test_is_connected_returns_true_when_camera_responds(manager):
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"name": "camera1", "connected": True}
    with patch.object(manager._client, "get", new=AsyncMock(return_value=mock_response)):
        result = await manager.is_connected("camera1")
    assert result is True


async def test_is_connected_returns_false_on_http_error(manager):
    with patch.object(
        manager._client,
        "get",
        new=AsyncMock(side_effect=httpx.ConnectError("refused"))
    ):
        result = await manager.is_connected("camera1")
    assert result is False
