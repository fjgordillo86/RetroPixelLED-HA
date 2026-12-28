"""Cliente HTTP del panel. No usar GET /config: cambia la pantalla y expone claves."""
import asyncio
import json

from aiohttp import ClientError, ClientSession, ClientTimeout

from homeassistant.exceptions import HomeAssistantError


class RetroPixelError(HomeAssistantError):
    """Error de comunicación con el panel."""


class RetroPixelApi:
    def __init__(self, session: ClientSession, host: str) -> None:
        self.host = host
        self._session = session
        self._lock = asyncio.Lock()  # el WebServer del ESP32 atiende de uno en uno

    async def _request(self, method, path, *, params=None, body=None, as_json=False):
        kwargs = {"params": params, "timeout": ClientTimeout(total=12)}
        if body is not None:
            kwargs["data"] = json.dumps(body, ensure_ascii=False).encode()
            kwargs["headers"] = {"Content-Type": "application/json"}
        async with self._lock:
            try:
                async with self._session.request(
                    method, f"http://{self.host}{path}", **kwargs
                ) as resp:
                    text = await resp.text()
                    if resp.status >= 400:
                        raise RetroPixelError(f"{path}: {resp.status} {text}")
                    return json.loads(text) if as_json else text
            except (ClientError, TimeoutError, ValueError) as err:
                raise RetroPixelError(f"Sin respuesta válida de {path}: {err}") from err

    async def get(self, path, params=None):
        return await self._request("GET", path, params=params, as_json=True)

    async def command(self, path, params=None):
        await self._request("GET", path, params=params)

    async def post(self, path, body=None):
        await self._request("POST", path, body=body)

    async def control(self, **values):
        await self.post("/control", values)
