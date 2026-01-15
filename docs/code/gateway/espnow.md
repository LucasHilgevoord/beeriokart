# ESP-NOW Transport

## Overview
The gateway uses ESP-NOW to send low-latency control packets to each kart. Peers are defined in `config.h` and wrapped by `network_config.h`.

## Initialization
`EspnowSender::setup()` configures WiFi in STA mode, initializes ESP-NOW, and registers all peers:

```cpp
WiFi.mode(WIFI_STA);
if (esp_now_init() != ESP_OK) {
    return;
}
addEspNowPeer(NetworkConfig::PEER_ADDRESSES[i]);
```

## Payload building
`sendControllerDataToPeer()` merges controller input and CAN bus feedback into a `KartCommand`, clamps rotation, and avoids sending duplicates with `PS4Handler::hasChanged()`.

```cpp
float magnitude = sqrt(controllerData.joystick_x * controllerData.joystick_x +
                       controllerData.joystick_y * controllerData.joystick_y);
float rotation = controllerData.joystick_x * magnitude;

senderData.rotation = clamp(rotation, -1.0, 1.0);
senderData.throttle = controllerData.throttle;
senderData.horn = controllerData.horn;
senderData.force_stop = playerRef.canRecv.force_stop;
senderData.slow_mode = playerRef.canRecv.slow_mode;
senderData.boost = playerRef.canRecv.boost_active;
```

## LED color tagging
Each packet includes `led_r`, `led_g`, and `led_b` so the kart can reflect the assigned player color.

## Optional receiver
`EspnowReceiver` can be enabled for debugging to print received packets in the main loop.
