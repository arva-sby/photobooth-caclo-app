import json
from typing import List
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self._connections: List[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self._connections.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self._connections:
            self._connections.remove(ws)

    async def broadcast(self, event: str, data: dict) -> None:
        message = json.dumps({"event": event, "data": data})
        dead = []
        for ws in list(self._connections):
            try:
                await ws.send_text(message)
            except (RuntimeError, OSError):
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)
