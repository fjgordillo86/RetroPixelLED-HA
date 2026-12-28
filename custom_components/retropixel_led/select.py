from homeassistant.components.select import SelectEntity
from homeassistant.helpers.restore_state import RestoreEntity

from .const import TEXT_COLORS
from .entity import RetroPixelEntity

PLAY = ["GIFs", "Reloj", "Rótulos"]
DYN = ["Fija", "Aleatoria", "Rotar"]
STYLES = ["Solid", "Aurora", "Rainbow", "Gradient", "Fuego", "Glitch"]
COLORS = ["Blanco", "Rojo", "Verde", "Azul", "Amarillo", "Cian", "Magenta", "Naranja", "Rosa"]
NO_BG = "Sin fondo"
CLOCK_TYPES = ["Lite", "Dinámico"]
POSITION_NAMES = ["Izquierda", "Centro", "Derecha"]


def _at(options, index):
    return options[index] if 0 <= index < len(options) else None


class RetroSelect(RetroPixelEntity, SelectEntity):
    def __init__(self, coordinator, key, name, options, current, select, group=None):
        super().__init__(coordinator, key, name, group)
        self._options, self._current, self._select = options, current, select

    @property
    def options(self):
        return self._options(self.coordinator.data)

    @property
    def current_option(self):
        value = self._current(self.coordinator.data)
        return value if value in self.options else None

    async def async_select_option(self, option):
        await self._select(self.coordinator.api, self.coordinator.data, option)
        await self.coordinator.refresh_all()


def _indexed(c, key, name, options, field, group=None):
    return RetroSelect(
        c, key, name, lambda d: options,
        lambda d: _at(options, d["status"][field]),
        lambda api, d, o: api.control(**{field: options.index(o)}), group)


class TextOption(RetroPixelEntity, SelectEntity, RestoreEntity):
    def __init__(self, coordinator, opt, name, options):
        super().__init__(coordinator, f"text_{opt}", name, "text")
        self._opt = opt
        self._attr_options = options

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state in self.options:
            self.coordinator.text_opts[self._opt] = last.state

    @property
    def current_option(self):
        return self.coordinator.text_opts[self._opt]

    async def async_select_option(self, option):
        self.coordinator.text_opts[self._opt] = option
        self.async_write_ha_state()


class ClockPosition(RetroPixelEntity, SelectEntity, RestoreEntity):
    """/status no informa de la posición: se muestra la última elegida en HA."""

    _attr_options = POSITION_NAMES
    _attr_current_option = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state in POSITION_NAMES:
            self._attr_current_option = last.state

    async def async_select_option(self, option):
        await self.coordinator.api.control(clockPos=POSITION_NAMES.index(option))
        self._attr_current_option = option
        self.async_write_ha_state()


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data

    def clock_type(d):
        face = d["status"]["dynClock"]
        if face:
            c.last_face = face
        return CLOCK_TYPES[bool(face)]

    modes = PLAY if c.has_signs else PLAY[:2]
    entities = [
        _indexed(c, "play_mode", "Modo", modes, "playMode"),
        RetroSelect(c, "clock_type", "Tipo de reloj", lambda d: CLOCK_TYPES, clock_type,
                    lambda api, d, o: api.control(
                        dynClock=c.last_face if o == CLOCK_TYPES[1] else 0)),
        RetroSelect(c, "playlist", "Playlist",
                    lambda d: d["playlists"].get("items", []),
                    lambda d: d["status"].get("activePlaylist"),
                    lambda api, d, o: api.post("/playlist", {"name": o}), "gifs"),
        _indexed(c, "clock_style", "Estilo", STYLES, "clockStyle", "clock"),
        _indexed(c, "clock_color", "Color", COLORS, "clockColorIndex", "clock"),
        RetroSelect(c, "background", "Fondo",
                    lambda d: [NO_BG, *d["backgrounds"].get("items", [])],
                    lambda d: d["backgrounds"].get("active") or NO_BG,
                    lambda api, d, o: api.control(clockBg="" if o == NO_BG else o), "clock"),
        ClockPosition(c, "clock_pos", "Posición", "clock"),
        RetroSelect(c, "face", "Tema", lambda d: d["faces"],
                    lambda d: _at(d["faces"], d["status"]["dynClock"] - 1),
                    lambda api, d, o: api.control(dynClock=d["faces"].index(o) + 1), "dynamic"),
        _indexed(c, "dyn_mode", "Cambio de tema", DYN, "dynMode", "dynamic"),
        TextOption(c, "color", "Color", list(TEXT_COLORS)),
        TextOption(c, "font", "Fuente", ["light", "regular", "semibold", "bold"]),
        TextOption(c, "effect", "Efecto", ["scroll", "rise", "letters", "fade", "rain"]),
    ]
    if "textSize" in c.data["status"]:
        entities.append(TextOption(c, "size", "Tamaño", ["Normal", "Grande"]))
    if c.has_signs:
        entities.append(RetroSelect(
            c, "sign", "Rótulo",
            lambda d: [s["n"] for s in d["signs"].get("lista", [])],
            lambda d: d["signs"].get("activo"),
            lambda api, d, o: api.command(
                "/rotulo", {"f": o, "mode": d["signs"].get("efecto", "2d")}), "signs"))
    async_add_entities(entities)
