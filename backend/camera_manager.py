import httpx

DIGICAM_BASE = "http://localhost:5513"


class CameraManager:
    def __init__(self, base_url: str = DIGICAM_BASE):
        self._base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(base_url=self._base_url, timeout=10.0)

    async def list_cameras(self) -> list:
        r = await self._client.get("/api/cameras")
        r.raise_for_status()
        return r.json()

    async def capture(self, camera_name: str, save_to: str) -> str:
        r = await self._client.get(
            f"/api/cameras/{camera_name}/capture",
            params={"filename": save_to}
        )
        r.raise_for_status()
        return r.json()["filename"]

    async def live_view_url(self, camera_name: str) -> str:
        return f"{self._base_url}/api/cameras/{camera_name}/liveview"

    async def is_connected(self, camera_name: str) -> bool:
        try:
            r = await self._client.get(f"/api/cameras/{camera_name}")
            r.raise_for_status()
            return True
        except (httpx.TransportError, httpx.HTTPStatusError):
            return False

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        await self.close()
