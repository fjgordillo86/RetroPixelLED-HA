from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory

from .entity import RetroPixelEntity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data

    async def stop_sign():
        await c.api.command("/rotulo", {"stop": "1"})
        await c.refresh_all()

    buttons = [
        ActionButton(c, "text_send", "Reenviar último texto", "text", c.send_text),
        ActionButton(c, "text_stop", "Parar texto", "text", c.stop_text),
        OtaButton(c, "ota", "Buscar actualización"),
    ]
    if c.has_signs:
        buttons.append(ActionButton(c, "sign_stop", "Parar rótulo", "signs", stop_sign))
    async_add_entities(buttons)


class ActionButton(RetroPixelEntity, ButtonEntity):
    def __init__(self, coordinator, key, name, group, action):
        super().__init__(coordinator, key, name, group)
        self._action = action

    async def async_press(self):
        await self._action()


class OtaButton(RetroPixelEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.CONFIG

    async def async_press(self):
        await self.coordinator.api.post("/ota")  # el panel se reinicia
