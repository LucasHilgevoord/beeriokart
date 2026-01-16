

# ESP-NOW Sender Documentation

This documentation provides an overview and usage guide for the EspnowSender class, which handles sending PS4 controller data to ESP-NOW peers.

## Overview

The EspnowSender class manages ESP-NOW communication for sending controller inputs from a PS4 controller to multiple Karts. It:

* Initializes ESP-NOW.
* Adds karts (peers) from a predefined configuration.
* Formats controller input into a KartCommand structure.
* Sends controller data to the kart peers.

The system ensures synchronization using FreeRTOS semaphores and avoids sending redundant data.

---

## Dependencies

The code depends on the following libraries and files:

```cpp
#include <Arduino.h>
#include <esp_now.h>
#include <WiFi.h>
#include <algorithm>
#include "espnow_sender.h"
#include "data_model.h"
#include "PS4Handler.h"
#include "network_config.h"
#include "config.h"
#include "data_model.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include <stddef.h>

```

### Key external components

* **ESP-NOW:** For wireless peer-to-peer communication.
* **WiFi:** Required for ESP-NOW to function.
* **PS4Handler:** Tracks changes in PS4 controller data.
* **NetworkConfig:** Contains channel, encryption settings, peer addresses, and peer count.
* **Data Model:** Defines structures like `KartCommand`, `PS4ControllerData`, and `Players`.

---

## Class: `EspnowSender`

Manages ESP-NOW communication and sending controller data.

### Methods

#### `bool addEspNowPeer(const uint8_t address[6])`

Adds a peer device to ESP-NOW communication.

**Parameters:**

* `address[6]`: MAC address of the peer.

**Returns:**

* `true` if the peer was added successfully.
* `false` if adding the peer failed.

**Example:**

```cpp
uint8_t peerAddress[6] = {0x24, 0x6F, 0x28, 0xAA, 0xBB, 0xCC};
bool success = sender.addEspNowPeer(peerAddress);
```

---

#### `void setup()`

Initializes ESP-NOW and adds peers from `NetworkConfig::PEER_ADDRESSES`.

**Behavior:**

* Sets WiFi mode to `WIFI_STA`.
* Initializes ESP-NOW and prints error if it fails.
* Iterates through all peers and adds them.
* Prints the number of successfully added peers.

**Example Output:**

```
ESP-NOW peer 0 added
ESP-NOW peer 1 added
ESP-NOW initialized with 2 peers
```

---

#### `void sendControllerDataToPeer(size_t peerIndex, const PS4ControllerData &data, int i)`

Sends controller data for a single player to a specific peer.

**Parameters:**

* `peerIndex`: Index of the target peer in `NetworkConfig::PEER_ADDRESSES`.
* `data`: PS4 controller data.
* `i`: Index of the player (used to access player-specific structures).

**Behavior:**

1. Locks the player semaphore for thread safety.
2. Computes rotation based on joystick input.
3. Updates `KartCommand` with controller input and CAN bus data (boost, slow mode, force stop).
4. Checks if data has changed using `PS4Handler::hasChanged` to avoid redundant sending.
5. Sets LED color based on player ID.
6. Sends the `KartCommand` via `esp_now_send`.
7. Releases the semaphore.


---


## Data Structures

### `KartCommand`

Represents the command to be sent to a peer.

**Fields:**

* `player_id`
* `rotation` (joystick rotation)
* `throttle`
* `horn`
* `force_stop`
* `slow_mode`
* `boost`
* `led_r`, `led_g`, `led_b` (LED color)

### `PS4ControllerData`

Holds raw data from the PS4 controller.

**Fields:**

* `player_id`
* `joystick_x`, `joystick_y`
* `throttle`
* `horn`

### `Players`

Holds player-specific data.

**Fields:**

* `KartCommand senderData`
* `PS4ControllerData controllerData`
* `CANData canRecv`

---

