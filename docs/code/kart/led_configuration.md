# LED Configuration

## Overview
The kart uses a single WS2812 LED driven by the RMT peripheral. Color updates are controlled by the LED task and can be updated directly from ESP-NOW packets.

## Hardware pin
The LED pin is defined in `code/kart/kartV2/include/led.h`:

```cpp
#define LED_GPIO_PIN GPIO_NUM_48
```

## Initialization
`TaskLed` initializes the RMT channel, sets up the WS2812 encoder, and clears the LED on boot.

## Color updates
The gateway sends RGB values with each control packet. These values are applied on the kart through `led_set_color()`:

```cpp
led_set_color(controller_data->led_r,
              controller_data->led_g,
              controller_data->led_b);
```

## API
- `led_init()` initializes the LED hardware.
- `led_set_color(r, g, b)` sets the LED to a specific RGB value.
- `led_send_command(cmd, duration_ms)` supports basic on/off and blink behaviors.
