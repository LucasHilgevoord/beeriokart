# Build & Flash

## Overview
Gateway is built with PlatformIO using the Arduino framework and a Bluepad32 fork for controller support.

## Hardware requirement
It is important to run this on an **ESP32 (classic)**. Do not use ESP32-S3 or ESP32-C3, because those builds rely on BLE and the PS4 controller requires Bluetooth Classic, which Bluepad32 uses.

## PlatformIO config
Key settings from `platformio.ini`:

```ini
[env:esp32dev]
platform = espressif32@6.10.0
board = esp32dev
framework = arduino

platform_packages =
  framework-arduinoespressif32@https://github.com/maxgerhardt/pio-framework-bluepad32/archive/refs/heads/main.zip

monitor_speed = 115200
```

## Build and upload
- Open `code/gateway` in VS Code.
- Use PlatformIO: "Upload".

CLI alternative:

```bash
cd code/gateway
pio run -t upload
```

## Serial monitor

```bash
cd code/gateway
pio device monitor -b 115200
```

## Notes
`sdkconfig.esp32dev` is checked in for this environment.
