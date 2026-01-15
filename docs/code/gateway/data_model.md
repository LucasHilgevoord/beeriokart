# Data Model & Config

## Core data structs
The gateway keeps input and command data in simple C structs:

```cpp
struct PS4ControllerData {
    float joystick_x;
    float joystick_y;
    float throttle;
    bool horn;
    int player_id;
    bool item;
};

struct KartCommand {
    float rotation;
    float throttle;
    bool boost;
    bool horn;
    int player_id;
    bool force_stop;
    bool slow_mode;
    uint8_t led_r;
    uint8_t led_g;
    uint8_t led_b;
};

struct sendControls {
    int player_id;
    bool item_btn;
};

struct receiveControls {
    int player_id;
    bool force_stop;
    bool boost_active;
    bool slow_mode;
};
```

## Player state
All per-player data is grouped in the `Players` struct and stored in the global `player` array:

```cpp
struct Players {
    PS4ControllerData controllerData;
    sendControls canSender;
    receiveControls canRecv;
    KartCommand senderData;
};
```

## Message types
The CAN bus message types are encoded in a small enum:

```cpp
enum MessageType {
    CONNECT = 1,
    CONTROLS = 2,
};
```

## Config
`config.h` defines peer MAC addresses, player count, and LED colors:

```cpp
const uint8_t PEER_MAC_ADDRESSES[][6] = { /* ... */ };
const int MAX_PLAYERS = 4;
const PlayerColor PLAYER_COLORS[] = {
    {255, 165, 0},
    {0, 255, 0},
    {0, 0, 255},
    {128, 0, 128}
};
```

`network_config.h` wraps these values and sets the ESP-NOW channel and encryption flag:

```cpp
namespace NetworkConfig {
    static constexpr const uint8_t (*PEER_ADDRESSES)[6] = PEER_MAC_ADDRESSES;
    static constexpr size_t PEER_COUNT = NUM_PEERS;
    static constexpr uint8_t CHANNEL = 0;
    static constexpr bool ENCRYPT = false;
}
```
