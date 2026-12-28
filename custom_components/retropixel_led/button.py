from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory

from .entity import RetroPixelEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([OtaButton(entry.runtime_data, "ota", "Buscar actualización")])


class OtaButton(RetroPixelEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.CONFIG

    async def async_press(self):
        await self.coordinator.api.post("/ota")  # el panel se reinicia
