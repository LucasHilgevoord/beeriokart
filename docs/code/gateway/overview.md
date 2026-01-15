# Gateway Overview

## Overview
The gateway is the controller bridge between the PS4 controllers and the kart. It runs on an ESP32, reads input via Bluepad32, combines it with state coming back over CAN bus, and sends a compact command packet to each kart over ESP-NOW.

The entry point is `code/gateway/src/main.cpp`.

## Structure
- `src/`: main runtime and task setup.
- `include/`: data models, configuration, and module headers.
- `lib/`: third-party libraries.
- `test/`: test stubs and notes.
- `platformio.ini`: PlatformIO build configuration.

## Responsibilities
- Pair and manage multiple PS4 controllers.
- Normalize input and store per-player data.
- Combine controller input with CAN bus status flags.
- Send `KartCommand` updates over ESP-NOW.
