from homeassistant.components.number import NumberEntity, NumberMode, RestoreNumber

from .entity import RetroPixelEntity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    extra = []
    if "textRepeat" in c.data["status"]:
        extra.append(TextNumber(c, "repeat", "Repeticiones (0 = sin límite)", 0, 50, 1, None))
    async_add_entities([
        *extra,
        BrightnessNumber(c, "brightness", "Brillo"),
        RotationNumber(c, "dyn_rot", "Minutos de rotación", "dynamic"),
        TextNumber(c, "speed", "Retardo de scroll", 5, 200, 1),
        TextNumber(c, "pause", "Pausa", 500, 30000, 500),
    ])


class BrightnessNumber(RetroPixelEntity, NumberEntity):
    _attr_native_min_value = 1
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "%"
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:brightness-6"

    @property
    def native_value(self):
        return round(self.status["brightness"] * 100 / 255)

    async def async_set_native_value(self, value):
        await self.coordinator.api.control(brightness=round(value * 255 / 100))
        await self.coordinator.async_request_refresh()


class RotationNumber(RetroPixelEntity, NumberEntity):
    _attr_native_min_value = 1
    _attr_native_max_value = 240
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "min"
    _attr_mode = NumberMode.BOX

    @property
    def native_value(self):
        return self.status["dynRot"]

    async def async_set_native_value(self, value):
        await self.coordinator.api.control(dynRot=int(value))
        await self.coordinator.async_request_refresh()


class TextNumber(RetroPixelEntity, RestoreNumber):
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator, opt, name, low, high, step, unit="ms"):
        super().__init__(coordinator, f"text_{opt}", name, "text")
        self._opt = opt
        self._attr_native_unit_of_measurement = unit
        self._attr_native_min_value = low
        self._attr_native_max_value = high
        self._attr_native_step = step

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_number_data()
        if last and last.native_value is not None:
            self.coordinator.text_opts[self._opt] = int(last.native_value)

    @property
    def native_value(self):
        return self.coordinator.text_opts[self._opt]

    async def async_set_native_value(self, value):
        self.coordinator.text_opts[self._opt] = int(value)
        self.async_write_ha_state()
