import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

import settings as settings_module
from camera_manager import CameraManager
from session_manager import SessionManager
from ws_manager import ConnectionManager

ws_manager = ConnectionManager()
_settings = settings_module.load()
session_manager = SessionManager(_settings, ws_manager.broadcast)
camera_manager = CameraManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await camera_manager.close()


app = FastAPI(lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/settings")
async def get_settings():
    return _settings


@app.post("/settings")
async def update_settings(new_settings: dict):
    global _settings
    _settings = settings_module.merge(_settings, new_settings)
    settings_module.save(_settings)
    session_manager.update_settings(_settings)
    return _settings


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    # Send current state immediately on connect
    await websocket.send_text(json.dumps({"event": "state_change", "data": {"state": "attract"}}))
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({"event": "error", "data": {"message": "invalid JSON"}}))
                continue
            event = msg.get("event")

            if event == "start_session":
                await session_manager.start_session()

            elif event == "capture_start":
                await session_manager.on_capture_start()

            elif event == "keep_photo":
                await session_manager.keep_photo()

            elif event == "retake_photo":
                await session_manager.retake_photo()

            elif event == "end_session":
                await session_manager.end_session()

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
