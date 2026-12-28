# Retro Pixel LED Lite para Home Assistant

## Instalación
1. Marketplace → Añadir desde un enlace → https://github.com/fjgordillo86/RetroPixelLED-HA
2. En Buscar → Retro Pixel LED Lite e instralamos.
3. Se detecta por mDNS o indicando la IP.

El panel necesita el WiFi activo y permanente (Texto y Configuración APP activados).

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
