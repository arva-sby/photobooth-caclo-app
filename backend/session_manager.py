from enum import Enum
from typing import List, Optional, Callable, Awaitable
import uuid


class SessionState(Enum):
    ATTRACT = "attract"
    COUNTDOWN = "countdown"
    CAPTURING = "capturing"
    PREVIEW = "preview"
    PROCESSING = "processing"
    REVIEW = "review"


class Session:
    def __init__(self, photos_per_session: int):
        self.id = str(uuid.uuid4())
        self.photos_per_session = photos_per_session
        self.captured_photos: List[str] = []
        self.state = SessionState.ATTRACT

    @property
    def is_complete(self) -> bool:
        return len(self.captured_photos) == self.photos_per_session


class SessionManager:
    def __init__(
        self,
        settings: dict,
        broadcast: Callable[[str, dict], Awaitable[None]]
    ):
        self._settings = settings
        self._broadcast = broadcast
        self._session: Optional[Session] = None

    @property
    def current_session(self) -> Optional[Session]:
        return self._session

    async def start_session(self) -> Session:
        if self._session is not None:
            return self._session
        self._session = Session(self._settings["session"]["photos_per_session"])
        self._session.state = SessionState.COUNTDOWN
        await self._broadcast("state_change", {
            "state": SessionState.COUNTDOWN.value,
            "session_id": self._session.id,
            "shot_number": 1,
            "total_shots": self._session.photos_per_session,
        })
        return self._session

    async def on_capture_start(self) -> None:
        if not self._session or self._session.state != SessionState.COUNTDOWN:
            return
        self._session.state = SessionState.CAPTURING
        await self._broadcast("state_change", {
            "state": SessionState.CAPTURING.value,
            "session_id": self._session.id,
        })

    async def on_capture_done(self, photo_path: str) -> None:
        if not self._session:
            return
        if self._session.state != SessionState.CAPTURING:
            return
        self._session.captured_photos.append(photo_path)
        self._session.state = SessionState.PREVIEW
        await self._broadcast("state_change", {
            "state": SessionState.PREVIEW.value,
            "session_id": self._session.id,
            "photo_path": photo_path,
            "shot_number": len(self._session.captured_photos),
            "total_shots": self._session.photos_per_session,
        })

    async def keep_photo(self) -> None:
        if not self._session:
            return
        if self._session.state != SessionState.PREVIEW:
            return
        if self._session.is_complete:
            self._session.state = SessionState.PROCESSING
            await self._broadcast("state_change", {
                "state": SessionState.PROCESSING.value,
                "session_id": self._session.id,
            })
        else:
            next_shot = len(self._session.captured_photos) + 1
            self._session.state = SessionState.COUNTDOWN
            await self._broadcast("state_change", {
                "state": SessionState.COUNTDOWN.value,
                "session_id": self._session.id,
                "shot_number": next_shot,
                "total_shots": self._session.photos_per_session,
            })

    async def retake_photo(self) -> None:
        if not self._session:
            return
        if self._session.state != SessionState.PREVIEW:
            return
        if self._session.captured_photos:
            self._session.captured_photos.pop()
        shot_number = len(self._session.captured_photos) + 1
        self._session.state = SessionState.COUNTDOWN
        await self._broadcast("state_change", {
            "state": SessionState.COUNTDOWN.value,
            "session_id": self._session.id,
            "shot_number": shot_number,
            "total_shots": self._session.photos_per_session,
        })

    async def on_processing_complete(self, results: dict) -> None:
        if not self._session:
            return
        self._session.state = SessionState.REVIEW
        await self._broadcast("state_change", {
            "state": SessionState.REVIEW.value,
            "session_id": self._session.id,
            **results,
        })

    async def end_session(self) -> None:
        self._session = None
        await self._broadcast("state_change", {"state": SessionState.ATTRACT.value})

    def update_settings(self, settings: dict) -> None:
        self._settings = settings
