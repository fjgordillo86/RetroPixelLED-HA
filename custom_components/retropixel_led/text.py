from homeassistant.components.text import TextEntity
from homeassistant.helpers.restore_state import RestoreEntity

from .entity import RetroPixelEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([MessageText(entry.runtime_data, "message", "Enviar texto", "text")])


class MessageText(RetroPixelEntity, TextEntity, RestoreEntity):
    """Al escribir y confirmar, el texto se envía al panel."""

    _attr_native_max = 180
    _attr_icon = "mdi:message-text"

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in ("unknown", "unavailable"):
            self.coordinator.last_text = last.state

    @property
    def native_value(self):
        return self.coordinator.last_text

    async def async_set_value(self, value):
        if value:
            await self.coordinator.send_text(value)
