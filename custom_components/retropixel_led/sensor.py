from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory

from .entity import RetroPixelEntity

SENSORS = [
    ("rssi", "Señal WiFi", "dBm", SensorDeviceClass.SIGNAL_STRENGTH),
    ("heapFree", "Memoria libre", "B", SensorDeviceClass.DATA_SIZE),
    ("uptime", "Tiempo encendido", "s", SensorDeviceClass.DURATION),
]


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(DiagSensor(entry.runtime_data, *s) for s in SENSORS)


class DiagSensor(RetroPixelEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key, name, unit, device_class):
        super().__init__(coordinator, key, name)
        self._key = key
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class

    @property
    def native_value(self):
        return self.coordinator.data["diag"].get(self._key)
