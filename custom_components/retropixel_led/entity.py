from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo, format_mac
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

GROUPS = {
    "gifs": "GIFs",
    "clock": "Reloj Lite",
    "dynamic": "Reloj dinámico",
    "text": "Texto",
    "signs": "Rótulos",
}


def panel_info(coordinator) -> DeviceInfo:
    status = coordinator.data["status"]
    mac = status.get("mac")
    return DeviceInfo(
        identifiers={(DOMAIN, coordinator.config_entry.unique_id)},
        connections={(CONNECTION_NETWORK_MAC, format_mac(mac))} if mac else set(),
        name="Retro Pixel LED",
        manufacturer="fjgordillo86",
        model="RetroPixel LED Lite",
        sw_version=status.get("fw"),
        configuration_url=f"http://{coordinator.api.host}",
    )


class RetroPixelEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key: str, name: str, group: str | None = None) -> None:
        super().__init__(coordinator)
        uid = coordinator.config_entry.unique_id
        self._attr_unique_id = f"{uid}_{key}"
        self._attr_name = name
        if group is None:
            self._attr_device_info = panel_info(coordinator)
        else:
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, f"{uid}_{group}")},
                via_device=(DOMAIN, uid),
                name=f"Retro Pixel {GROUPS[group]}",
                model="RetroPixel LED Lite",
                manufacturer="fjgordillo86",
            )

    @property
    def status(self):
        return self.coordinator.data["status"]
