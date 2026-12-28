import voluptuous as vol

from homeassistant.components.light import ATTR_BRIGHTNESS, ColorMode, LightEntity
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_platform

from .entity import RetroPixelEntity

RGB = vol.All(vol.Coerce(tuple), vol.ExactSequence((cv.byte, cv.byte, cv.byte)))


def _hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*rgb)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([PanelLight(entry.runtime_data, "panel", "Panel")])
    platform = entity_platform.async_get_current_platform()
    platform.async_register_entity_service("send_text", {
        vol.Required("text"): vol.All(cv.string, vol.Length(min=1, max=180)),
        vol.Optional("color", default=(255, 255, 255)): RGB,
        vol.Optional("speed", default=30): vol.All(vol.Coerce(int), vol.Range(5, 200)),
        vol.Optional("font", default="bold"): vol.In(["light", "regular", "semibold", "bold"]),
        vol.Optional("effect", default="scroll"): vol.In(["scroll", "rise", "letters", "fade", "rain"]),
        vol.Optional("repeat", default=0): vol.All(vol.Coerce(int), vol.Range(0, 50)),
        vol.Optional("size"): vol.All(vol.Coerce(int), vol.Range(1, 2)),
        vol.Optional("pause", default=3000): vol.All(vol.Coerce(int), vol.Range(500, 30000)),
    }, "async_send_text")
    platform.async_register_entity_service("show_sign", {
        vol.Required("name"): cv.matches_regex(r"^[A-Za-z0-9_-]+$"),
        vol.Optional("mode", default="2d"): vol.In(["2d", "spin360", "gimbal"]),
    }, "async_show_sign")
    platform.async_register_entity_service("stop", {}, "async_stop")
    platform.async_register_entity_service(
        "set_clock_color", {vol.Required("color"): RGB}, "async_set_clock_color")


class PanelLight(RetroPixelEntity, LightEntity):
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}

    @property
    def is_on(self):
        return not self.status["isSleeping"]

    @property
    def brightness(self):
        return self.status["brightness"]

    async def async_turn_on(self, **kwargs):
        api = self.coordinator.api
        if not self.is_on:
            await api.post("/timer/toggle", {"sleep": False})
        if ATTR_BRIGHTNESS in kwargs:
            await api.control(brightness=kwargs[ATTR_BRIGHTNESS])
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs):
        await self.coordinator.api.post("/timer/toggle", {"sleep": True})
        await self.coordinator.async_request_refresh()

    async def async_send_text(self, text, color, speed, font, effect, pause, size=None, repeat=0):
        extra = {} if size is None else {"size": size}
        await self.coordinator.api.post("/texto", {
            "text": text, "color": _hex(color), "speed": speed,
            "font": font, "effect": effect, "pause": pause, "repeat": repeat, **extra})
        await self.coordinator.async_request_refresh()

    async def async_show_sign(self, name, mode):
        await self.coordinator.api.command("/rotulo", {"f": name, "mode": mode})
        await self.coordinator.refresh_all()

    async def async_stop(self):
        if self.status.get("textEnable"):
            await self.coordinator.api.post("/texto", {"cmd": "STOP"})
        if self.coordinator.has_signs:  # sin rótulos, /rotulo da error
            await self.coordinator.api.command("/rotulo", {"stop": "1"})
        await self.coordinator.refresh_all()

    async def async_set_clock_color(self, color):
        await self.coordinator.api.control(clockColorHex=_hex(color))
        await self.coordinator.async_request_refresh()
