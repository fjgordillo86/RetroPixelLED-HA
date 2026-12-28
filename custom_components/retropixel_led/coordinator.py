import logging
from datetime import timedelta

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import RetroPixelApi, RetroPixelError
from .const import DIAG_EVERY, DOMAIN, LISTS_EVERY, SCAN_SECONDS, TEXT_COLORS

_LOGGER = logging.getLogger(__name__)


class RetroPixelCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry, api: RetroPixelApi) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_SECONDS),
        )
        self.api = api
        self._cycle = 0
        # Ajustes con los que se envía el texto (se guardan en HA)
        self.text_opts = {"color": "Blanco", "font": "bold", "effect": "scroll",
                          "speed": 30, "pause": 3000, "size": "Normal", "repeat": 0}
        self.last_text = ""
        self.last_face = 1
        self._cache = {"diag": {}, "playlists": {}, "signs": {}, "backgrounds": {}, "faces": []}

    async def _optional(self, key, path):
        try:
            self._cache[key] = await self.api.get(path)
        except RetroPixelError as err:
            _LOGGER.debug("%s", err)

    async def _async_update_data(self):
        try:
            status = await self.api.get("/status")
        except RetroPixelError as err:
            self._cycle = 0  # al volver se recarga todo
            raise UpdateFailed(str(err)) from err
        if self._cycle % DIAG_EVERY == 0:
            await self._optional("diag", "/diag")
        if self._cycle % LISTS_EVERY == 0:
            await self._optional("playlists", "/playlists")
            await self._optional("signs", "/rotulos")
            await self._optional("backgrounds", "/reloj/fondos")
            await self._optional("faces", "/dynfaces")
        self._cycle += 1
        return {"status": status, **self._cache}

    @property
    def has_signs(self) -> bool:
        return bool(self.data and self.data.get("signs"))

    async def send_text(self, text=None):
        text = text or self.last_text
        if not text:
            raise RetroPixelError("No hay ningún texto que enviar")
        o = self.text_opts
        size = {}
        if "textSize" in self.data["status"]:
            size = {"size": 2 if o["size"] == "Grande" else 1}
        await self.api.post("/texto", {
            **size, "repeat": o["repeat"],
            "text": text, "color": TEXT_COLORS[o["color"]], "font": o["font"],
            "effect": o["effect"], "speed": o["speed"], "pause": o["pause"]})
        self.last_text = text
        await self.async_request_refresh()

    async def stop_text(self):
        await self.api.post("/texto", {"cmd": "STOP"})
        await self.async_request_refresh()

    async def refresh_all(self):
        self._cycle = 0
        await self.async_request_refresh()
