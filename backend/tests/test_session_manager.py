import pytest
from unittest.mock import AsyncMock
from session_manager import SessionManager, SessionState


@pytest.fixture
def broadcast():
    return AsyncMock()


@pytest.fixture
def manager(default_settings, broadcast):
    return SessionManager(default_settings, broadcast)


async def test_start_session_transitions_to_countdown(manager, broadcast):
    session = await manager.start_session()
    assert session.state == SessionState.COUNTDOWN
    call_args = broadcast.call_args
    assert call_args[0][0] == "state_change"
    assert call_args[0][1]["state"] == "countdown"
    assert call_args[0][1]["shot_number"] == 1
    assert call_args[0][1]["total_shots"] == 4


async def test_on_capture_done_transitions_to_preview(manager, broadcast):
    await manager.start_session()
    await manager.on_capture_start()
    await manager.on_capture_done("/sessions/abc/shot1.jpg")
    session = manager.current_session
    assert session.state == SessionState.PREVIEW
    assert len(session.captured_photos) == 1
    call_args = broadcast.call_args
    assert call_args[0][1]["state"] == "preview"
    assert call_args[0][1]["photo_path"] == "/sessions/abc/shot1.jpg"
    assert call_args[0][1]["shot_number"] == 1


async def test_keep_photo_advances_to_next_countdown(manager, broadcast):
    await manager.start_session()
    await manager.on_capture_start()
    await manager.on_capture_done("/sessions/abc/shot1.jpg")
    await manager.keep_photo()
    session = manager.current_session
    assert session.state == SessionState.COUNTDOWN
    call_args = broadcast.call_args
    assert call_args[0][1]["shot_number"] == 2


async def test_keep_last_photo_transitions_to_processing(manager, broadcast):
    await manager.start_session()
    for i in range(1, 4):
        await manager.on_capture_start()
        await manager.on_capture_done(f"/sessions/abc/shot{i}.jpg")
        await manager.keep_photo()
    # 4th shot
    await manager.on_capture_start()
    await manager.on_capture_done("/sessions/abc/shot4.jpg")
    await manager.keep_photo()
    session = manager.current_session
    assert session.state == SessionState.PROCESSING
    call_args = broadcast.call_args
    assert call_args[0][1]["state"] == "processing"


async def test_retake_removes_last_photo_and_goes_to_countdown(manager, broadcast):
    await manager.start_session()
    await manager.on_capture_start()
    await manager.on_capture_done("/sessions/abc/shot1.jpg")
    await manager.retake_photo()
    session = manager.current_session
    assert session.state == SessionState.COUNTDOWN
    assert len(session.captured_photos) == 0
    call_args = broadcast.call_args
    assert call_args[0][1]["shot_number"] == 1


async def test_on_processing_complete_transitions_to_review(manager, broadcast):
    await manager.start_session()
    for i in range(1, 5):
        await manager.on_capture_start()
        await manager.on_capture_done(f"/sessions/abc/shot{i}.jpg")
        if i < 4:
            await manager.keep_photo()
    await manager.keep_photo()
    results = {"qr_url": "http://192.168.1.1:8080/download/abc", "gif_path": "/sessions/abc/out.gif"}
    await manager.on_processing_complete(results)
    session = manager.current_session
    assert session.state == SessionState.REVIEW
    call_args = broadcast.call_args
    assert call_args[0][1]["state"] == "review"
    assert call_args[0][1]["qr_url"] == "http://192.168.1.1:8080/download/abc"


async def test_end_session_clears_session_and_broadcasts_attract(manager, broadcast):
    await manager.start_session()
    await manager.end_session()
    assert manager.current_session is None
    call_args = broadcast.call_args
    assert call_args[0][1]["state"] == "attract"


async def test_start_session_while_active_is_idempotent(manager, broadcast):
    session1 = await manager.start_session()
    session2 = await manager.start_session()
    assert session1 is session2
    assert broadcast.call_count == 1


async def test_retake_photo_before_any_shot_is_a_no_op(manager, broadcast):
    await manager.start_session()
    broadcast.reset_mock()
    # In COUNTDOWN state (not PREVIEW) — retake should be ignored
    await manager.retake_photo()
    broadcast.assert_not_called()
    assert manager.current_session.state == SessionState.COUNTDOWN
