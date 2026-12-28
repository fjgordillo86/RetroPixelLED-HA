import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import format_mac

from .api import RetroPixelApi, RetroPixelError
from .const import DOMAIN

TITLE = "Retro Pixel LED"


class RetroPixelConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1
    _host: str

    async def _probe(self, host):
        status = await RetroPixelApi(async_get_clientsession(self.hass), host).get("/status")
        if "playMode" not in status or "fwNum" not in status:
            raise RetroPixelError("No es un Retro Pixel LED")
        # Sin MAC en /status (firmware antiguo) solo puede haber un panel
        mac = status.get("mac")
        await self.async_set_unique_id(format_mac(mac) if mac else DOMAIN)
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip().removeprefix("http://").rstrip("/")
            try:
                await self._probe(host)
            except RetroPixelError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title=TITLE, data={CONF_HOST: host})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_HOST, default="retropixel.local"): str}),
            errors=errors,
        )

    async def async_step_zeroconf(self, discovery_info):
        self._host = str(discovery_info.ip_address)
        try:
            await self._probe(self._host)
        except RetroPixelError:
            return self.async_abort(reason="cannot_connect")
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title=TITLE, data={CONF_HOST: self._host})
        self._set_confirm_only()
        return self.async_show_form(
            step_id="confirm", description_placeholders={"host": self._host}
        )
