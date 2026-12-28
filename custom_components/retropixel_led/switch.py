from homeassistant.components.switch import SwitchEntity

from .entity import RetroPixelEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([RandomSwitch(entry.runtime_data, "random", "Reproducción aleatoria", "gifs")])


class RandomSwitch(RetroPixelEntity, SwitchEntity):
    @property
    def is_on(self):
        return bool(self.status["randomMode"])

    async def _set(self, value):
        await self.coordinator.api.control(randomMode=value)
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, **kwargs):
        await self._set(True)

    async def async_turn_off(self, **kwargs):
        await self._set(False)
