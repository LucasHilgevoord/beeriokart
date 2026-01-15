# ESP-NOW Receiving

## Overview
The kart listens for control packets over ESP-NOW. Incoming data is expected in the `CarCommand` format defined in `code/kart/kartV2/include/communication.h`, which mirrors the gateway `KartCommand` payload.

## Initialization
ESP-NOW is initialized inside `comm_init_espnow()`:

```cpp
ESP_ERROR_CHECK(esp_wifi_set_mode(ESPNOW_WIFI_MODE));
ESP_ERROR_CHECK(esp_wifi_start());
ESP_ERROR_CHECK(esp_wifi_set_ps(WIFI_PS_NONE));
ESP_ERROR_CHECK(esp_wifi_set_channel(ESPNOW_CHANNEL, WIFI_SECOND_CHAN_NONE));
ESP_ERROR_CHECK(esp_now_init());
ESP_ERROR_CHECK(esp_now_register_recv_cb(espnow_recv_cb));
```

The kart prints its MAC address on boot so it can be added to the gateway peer list.

## Receive callback
`espnow_recv_cb()` validates the payload size, copies the bytes into a `CarCommand`, and forwards it to `comm_process_espnow_data()`.

```cpp
if (len == sizeof(CarCommand)) {
    CarCommand controller_data;
    memcpy(&controller_data, data, sizeof(CarCommand));
    comm_process_espnow_data(&controller_data);
}
```

## Command mapping
`comm_process_espnow_data()` translates controller values to steering and throttle commands and updates kart status flags:

```cpp
float joy_x_norm = controller_data->rotation;
int16_t steering_angle = (int16_t)(joy_x_norm * STEERING_MAX_ANGLE);
steering_send_command(steering_angle);

float throttle_val = controller_data->throttle;
int16_t throttle_percent = (int16_t)(throttle_val * 100.0f);
throttle_send_command(throttle_percent);

throttle_set_boost(controller_data->boost);
throttle_set_force_stop(controller_data->force_stop);
throttle_set_slow_mode(controller_data->slow_mode);

led_set_color(controller_data->led_r, controller_data->led_g, controller_data->led_b);
```
