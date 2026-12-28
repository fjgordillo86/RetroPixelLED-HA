from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo, format_mac
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


class RetroPixelEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key: str, name: str) -> None:
        super().__init__(coordinator)
        uid = coordinator.config_entry.unique_id
        status = coordinator.data["status"]
        self._attr_unique_id = f"{uid}_{key}"
        self._attr_name = name
        mac = status.get("mac")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, uid)},
            connections={(CONNECTION_NETWORK_MAC, format_mac(mac))} if mac else set(),
            name="Retro Pixel LED",
            manufacturer="RetroPixel",
            model="LED Lite",
            sw_version=status.get("fw"),
            configuration_url=f"http://{coordinator.api.host}",
        )

    @property
    def status(self):
        return self.coordinator.data["status"]
