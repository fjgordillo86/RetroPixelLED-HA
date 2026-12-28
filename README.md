<p align="center">
  <img src="https://raw.githubusercontent.com/fjgordillo86/RetroPixelLED-HA/main/docs/img/logo.png" width="420" alt="Retro Pixel LED Lite">
</p>

<h1 align="center">Retro Pixel LED Lite para Home Assistant</h1>

<p align="center">
  Controla tu panel LED HUB75 desde Home Assistant, en local y sin MQTT ni YAML.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom">
  <img src="https://img.shields.io/github/v/tag/fjgordillo86/RetroPixelLED-HA?label=versi%C3%B3n" alt="Versión">
  <img src="https://img.shields.io/badge/conexi%C3%B3n-local-success" alt="Local">
</p>

<p align="center">
  <a href="https://github.com/fjgordillo86/RetroPixelLED-Lite">Firmware del panel</a> ·
  <a href="https://youtu.be/PCU4Z985G7Y">Vídeo de Retro Pixel LED</a> ·
  <a href="https://github.com/fjgordillo86/RetroPixelLED-HA/issues">Incidencias</a>
</p>

## ✨ Qué puedes hacer

- Encender, apagar y ajustar el brillo del panel.
- Elegir playlist de GIFs y reproducción aleatoria.
- Configurar el reloj Lite y los temas del reloj dinámico.
- Enviar mensajes desde tus automatizaciones.
- Lanzar actualizaciones OTA y vigilar señal WiFi, memoria y tiempo encendido.

## 📋 Requisitos

- Panel con [Retro Pixel LED Lite](https://github.com/fjgordillo86/RetroPixelLED-Lite).
- WiFi activo de forma permanente, con **Texto** y **Configuración APP** activados.
- [HACS](https://hacs.xyz) instalado en Home Assistant.

> El **tamaño** y las **repeticiones** del texto necesitan el firmware 3.2.1 o superior. Los **rótulos** solo aparecen si tu firmware los incluye.

## 🚀 Instalación

[![Abrir en HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=fjgordillo86&repository=RetroPixelLED-HA&category=integration)

1. En HACS, añade `https://github.com/fjgordillo86/RetroPixelLED-HA` como repositorio personalizado (tipo *Integración*).
2. Descarga **Retro Pixel LED Lite** y reinicia Home Assistant.
3. En **Ajustes → Dispositivos y servicios**, acepta el panel detectado o añádelo con su IP o `retropixel.local`.

## 🧩 Dispositivos y controles

| Dispositivo | Controles |
|---|---|
| **Panel** | Encendido, brillo, modo, tipo de reloj, actualización, diagnóstico |
| **GIFs** | Playlist, reproducción aleatoria |
| **Reloj Lite** | Estilo, color, fondo, posición |
| **Reloj dinámico** | Tema, cambio de tema, minutos de rotación |
| **Texto** | Mensaje, color, fuente, tamaño, efecto, retardo, pausa, repeticiones, reenviar, parar |
| **Rótulos** | Rótulo, parar |

## 📸 Capturas

<p align="center">
  <img src="https://raw.githubusercontent.com/fjgordillo86/RetroPixelLED-HA/main/docs/img/dispositivos.png" width="800" alt="Un dispositivo por cada función">
</p>

| Panel | Texto |
|---|---|
| <img src="https://raw.githubusercontent.com/fjgordillo86/RetroPixelLED-HA/main/docs/img/panel.png" alt="Controles y diagnóstico del panel"> | <img src="https://raw.githubusercontent.com/fjgordillo86/RetroPixelLED-HA/main/docs/img/texto.png" alt="Controles del modo texto"> |

## ⚡ Acciones

Todas se lanzan sobre la entidad de luz del panel.

| Acción | Para qué sirve |
|---|---|
| `retropixel_led.send_text` | Mostrar un mensaje |
| `retropixel_led.show_sign` | Mostrar un rótulo |
| `retropixel_led.stop` | Parar el texto o el rótulo |
| `retropixel_led.set_clock_color` | Cambiar el color del reloj (RGB) |

### Parámetros de `send_text`

| Parámetro | Valores | Por defecto |
|---|---|---|
| `text` | 1 a 180 caracteres | obligatorio |
| `color` | `[R, G, B]` | blanco |
| `font` | `light`, `regular`, `semibold`, `bold` | `bold` |
| `size` | `1` normal, `2` grande | el del panel |
| `effect` | `scroll`, `rise`, `letters`, `fade`, `rain` | `scroll` |
| `speed` | 5 a 200 ms (menos es más rápido) | 30 |
| `pause` | 500 a 30000 ms | 3000 |
| `repeat` | 0 a 50 (`0` = sin límite) | 0 |

## 🔔 Ejemplo: aviso del timbre

Sustituye `binary_sensor.timbre` por tu sensor.

```yaml
alias: Aviso de timbre en el panel
triggers:
  - trigger: state
    entity_id: binary_sensor.timbre
    to: "on"
actions:
  - action: retropixel_led.send_text
    target:
      entity_id: light.retro_pixel_led_panel
    data:
      text: "¡Están llamando al timbre!"
      color: [255, 128, 0]
      effect: rise
      repeat: 3
```

## 🛠️ Problemas frecuentes

- **No se detecta el panel:** añádelo manualmente con su IP.
- **No se puede enviar texto:** comprueba que **Texto** está activado en el panel.
- **Sin icono en HACS:** es una limitación de HACS con las integraciones personalizadas.

---

<p align="center">Creado por <a href="https://github.com/fjgordillo86">fjgordillo86</a></p>
