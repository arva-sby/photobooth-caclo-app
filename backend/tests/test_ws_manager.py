import pytest
import json
from unittest.mock import AsyncMock, MagicMock
from ws_manager import ConnectionManager


@pytest.fixture
def manager():
    return ConnectionManager()


def make_mock_ws():
    ws = MagicMock()
    ws.accept = AsyncMock()
    ws.send_text = AsyncMock()
    return ws


async def test_connect_accepts_websocket(manager):
    ws = make_mock_ws()
    await manager.connect(ws)
    ws.accept.assert_called_once()


async def test_broadcast_sends_to_all_connections(manager):
    ws1 = make_mock_ws()
    ws2 = make_mock_ws()
    await manager.connect(ws1)
    await manager.connect(ws2)
    await manager.broadcast("state_change", {"state": "attract"})
    expected = json.dumps({"event": "state_change", "data": {"state": "attract"}})
    ws1.send_text.assert_called_once_with(expected)
    ws2.send_text.assert_called_once_with(expected)


async def test_disconnect_removes_connection(manager):
    ws = make_mock_ws()
    await manager.connect(ws)
    manager.disconnect(ws)
    await manager.broadcast("state_change", {"state": "attract"})
    ws.send_text.assert_not_called()


async def test_broadcast_removes_broken_connection(manager):
    ws_good = make_mock_ws()
    ws_bad = make_mock_ws()
    ws_bad.send_text = AsyncMock(side_effect=RuntimeError("connection closed"))
    await manager.connect(ws_good)
    await manager.connect(ws_bad)
    # Should not raise
    await manager.broadcast("ping", {})
    ws_good.send_text.assert_called_once()
    # ws_bad should be auto-removed
    await manager.broadcast("ping", {})
    assert ws_good.send_text.call_count == 2
