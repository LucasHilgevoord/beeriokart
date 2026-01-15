# PS4 Controller Handling

## Overview
Controller support is implemented with Bluepad32. The `PS4Handler` class keeps track of connected gamepads and writes their input into the shared player state.

## Bluepad32 integration
Bluepad32 provides the Bluetooth Classic gamepad stack and exposes controllers through `ControllerPtr`. The gateway initializes the library and enables pairing at boot:

```cpp
BP32.setup(&ps4.onConnectedController, &ps4.onDisconnectedController);
BP32.enableNewBluetoothConnections(true);
```

Once connected, each controller is assigned to a player slot and its LED color is set to the configured player color.

## Connection lifecycle
- `onConnectedController`: picks the first free player slot, assigns the controller, and sets its LED color from `PLAYER_COLORS`.
- `onDisconnectedController`: clears the slot so it can be reused.

## LED configuration
Player colors are defined in `config.h` and are used in two places:
- The controller LED is set on connect.
- The same RGB values are injected into `KartCommand` so the kart LED matches the player.

```cpp
PlayerColor playerColor = PLAYER_COLORS[i];
ctl->setColorLED(playerColor.r, playerColor.g, playerColor.b);
```

```cpp
senderData.led_r = PLAYER_COLORS[i].r;
senderData.led_g = PLAYER_COLORS[i].g;
senderData.led_b = PLAYER_COLORS[i].b;
```

## Input mapping
The update step normalizes joystick and trigger input before storing it in `PS4ControllerData`.

```cpp
float joy_x = roundf((gp->axisX() / 512.0f) * 10) / 10;
float joy_y = roundf((gp->axisY() / 512.0f) * 10) / 10;
float throttle = roundf(((gp->throttle() - gp->brake()) / 1023.0f) * 10) / 10;
bool horn = gp->a();
bool item = gp->x();
```

## Update loop
`PS4Handler::update()` calls `BP32.update()` and updates every connected controller while holding `playerMutex`.
