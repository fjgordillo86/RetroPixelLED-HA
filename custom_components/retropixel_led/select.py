from homeassistant.components.select import SelectEntity

from .entity import RetroPixelEntity

PLAY = ["GIFs", "Reloj", "Rótulos"]
DYN = ["Fija", "Aleatoria", "Rotar"]
STYLES = ["Solid", "Aurora", "Rainbow", "Gradient", "Fuego", "Glitch"]
COLORS = ["Blanco", "Rojo", "Verde", "Azul", "Amarillo", "Cian", "Magenta", "Naranja", "Rosa"]
POSITIONS = ["0", "1", "2"]
NO_BG = "Sin fondo"
LITE = "Reloj Lite"


def _at(options, index):
    return options[index] if 0 <= index < len(options) else None


class RetroSelect(RetroPixelEntity, SelectEntity):
    def __init__(self, coordinator, key, name, options, current, select):
        super().__init__(coordinator, key, name)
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


def _indexed(c, key, name, options, field):
    return RetroSelect(
        c, key, name, lambda d: options,
        lambda d: _at(options, d["status"][field]),
        lambda api, d, o: api.control(**{field: options.index(o)}))


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    faces = lambda d: [LITE, *d["faces"]]
    async_add_entities([
        _indexed(c, "play_mode", "Modo", PLAY, "playMode"),
        _indexed(c, "dyn_mode", "Cambio de cara", DYN, "dynMode"),
        _indexed(c, "clock_style", "Estilo de reloj", STYLES, "clockStyle"),
        _indexed(c, "clock_color", "Color de reloj", COLORS, "clockColorIndex"),
        RetroSelect(c, "face", "Cara de reloj", faces,
                    lambda d: _at(faces(d), d["status"]["dynClock"]),
                    lambda api, d, o: api.control(dynClock=faces(d).index(o))),
        RetroSelect(c, "playlist", "Playlist",
                    lambda d: d["playlists"].get("items", []),
                    lambda d: d["status"].get("activePlaylist"),
                    lambda api, d, o: api.post("/playlist", {"name": o})),
        RetroSelect(c, "background", "Fondo de reloj",
                    lambda d: [NO_BG, *d["backgrounds"].get("items", [])],
                    lambda d: d["backgrounds"].get("active") or NO_BG,
                    lambda api, d, o: api.control(clockBg="" if o == NO_BG else o)),
        RetroSelect(c, "sign", "Rótulo",
                    lambda d: [s["n"] for s in d["signs"].get("lista", [])],
                    lambda d: d["signs"].get("activo"),
                    lambda api, d, o: api.command(
                        "/rotulo", {"f": o, "mode": d["signs"].get("efecto", "2d")})),
    ])
