from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import RetroPixelApi
from .coordinator import RetroPixelCoordinator
from .entity import panel_info

PLATFORMS = [Platform.BUTTON, Platform.LIGHT, Platform.NUMBER,
             Platform.SELECT, Platform.SENSOR, Platform.SWITCH, Platform.TEXT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    api = RetroPixelApi(async_get_clientsession(hass), entry.data[CONF_HOST])
    coordinator = RetroPixelCoordinator(hass, entry, api)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    # El panel se registra antes que sus sub-dispositivos
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, **panel_info(coordinator))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
