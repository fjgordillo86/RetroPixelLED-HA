# Retro Pixel LED Lite para Home Assistant

## Instalación
1. https://github.com/fjgordillo86/RetroPixelLED-HA
2. HACS → menú ⋮ → Repositorios personalizados → URL, tipo *Integración*.
3. Descarga, reinicia Home Assistant y añade la integración (se detecta por mDNS o indicando la IP).

El panel necesita el WiFi activo y permanente (Texto, Arcade o Configuración APP activados).

## Acciones (sobre la entidad de luz del panel)
`retropixel_led.send_text`, `retropixel_led.show_sign`, `retropixel_led.stop`, `retropixel_led.set_clock_color`

```yaml
action: retropixel_led.send_text
target:
  entity_id: light.retro_pixel_led_panel
data:
  text: "¡Están llamando al timbre!"
  color: [255, 128, 0]
  effect: rise
```
