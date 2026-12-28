import logging
from datetime import timedelta

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import RetroPixelApi, RetroPixelError
from .const import DIAG_EVERY, DOMAIN, LISTS_EVERY, SCAN_SECONDS

_LOGGER = logging.getLogger(__name__)


class RetroPixelCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry, api: RetroPixelApi) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_SECONDS),
        )
        self.api = api
        self._cycle = 0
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

    async def refresh_all(self):
        self._cycle = 0
        await self.async_request_refresh()
