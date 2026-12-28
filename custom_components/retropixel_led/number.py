from homeassistant.components.number import NumberEntity, NumberMode

from .entity import RetroPixelEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([RotationNumber(entry.runtime_data, "dyn_rot", "Minutos de rotación")])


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
