
# CAN Bus Module Documentation


## Overview

The `CanBus` class is responsible for:

* Initializing SPI communication with an MCP2515 CAN controller
* Configuring CAN bitrate and mode
* Sending player-related CAN messages (e.g. item button presses)
* Receiving and parsing CAN messages from other nodes
* Updating shared player state safely using FreeRTOS semaphores

This module acts as the communication between controller input and vehicle/game logic over CAN.

---

## Dependencies

```cpp
#include "CanBus.h"

extern "C" {
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "can.h"
#include "mcp2515.h"
#include "data_model.h"
#include <cstring>

#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_intr_alloc.h"
#include "esp_log.h"
#include "esp_task_wdt.h"

}
```

`Important` to ensure that the library are C compatible for the MCP2515 Library

External dependencies and concepts:

* **MCP2515 CAN Controller**
* **SPI (ESP32 SPI2 host)**
* **FreeRTOS Semaphores**
* **Player data model** (`player[]`)
* **ESP-IDF logging & error handling**
* **CAN message structures and enums**

---

## Hardware Configuration

### SPI Pin Mapping

| Signal | GPIO    |
| ------ | ------- |
| MISO   | GPIO 19 |
| MOSI   | GPIO 23 |
| SCLK   | GPIO 18 |
| CS     | GPIO 22 |

### SPI Configuration

* Clock speed: **1 MHz**
* SPI mode: **Mode 0**
* Queue size: **5**
* DMA: **Auto**

---

## Class: `CanBus`

Global instance:

```cpp
CanBus can;
```

Global CAN buffers:

```cpp
CAN_FRAME_t can_frame_rx[1];
CAN_FRAME frame;
```

---

## Methods

### `bool SPI_Init(void)`

Initializes the SPI bus and attaches the MCP2515 device.

**Responsibilities:**

* Configure SPI bus pins
* Initialize SPI bus
* Attach MCP2515 as an SPI device

**Returns:**

* `true` on successful initialization

**Notes:**

* Uses `SPI2_HOST`
* Uses `ESP_ERROR_CHECK()` to abort on failure

---

### `void init()`

Initializes the MCP2515 CAN controller.

**Steps:**

1. Initialize MCP2515 driver
2. Initialize SPI
3. Reset MCP2515
4. Set CAN bitrate to **500 kbps**
5. Switch MCP2515 to **Normal Mode**

**Configuration:**

* CAN bitrate: `CAN_500KBPS`
* Oscillator: `MCP_8MHZ`

---

### `void sendMessage(int i)`

Sends a CAN message when a player's item button state changes.

**Parameters:**

* `i`: Player index

**Behavior:**

1. Reads controller input (item button)
2. Compares current button state with last sent state
3. Sends a CAN message only on change
4. Updates `lastBtnState`

**CAN Frame Format:**

* **CAN ID:** `0x100 | CAN_EFF_FLAG`
* **DLC:** Size of `canSender` structure
* **Data:** Serialized `canSender`

**Thread Safety:**

* Uses `playerMutex` to protect shared player data

**Logging:**

* Logs success or failure using `ESP_LOGI` / `ESP_LOGE`

---

### `ERROR_t readMessage(can_frame &frame)`

Reads a CAN message from MCP2515 receive buffers.

**Parameters:**

* `frame`: Reference to store received CAN frame

**Returns:**

* `ERROR_OK` if a message is received
* `ERROR_NOMSG` if no message is available

**Behavior:**

* Checks RX buffer status (`RXB0`, `RXB1`)
* Reads from the first available buffer

---

### `void receiveMessage()`

Processes incoming CAN messages and updates player state accordingly.

**Workflow:**

1. Read CAN frame
2. Validate DLC length
3. Parse message type
4. Dispatch message based on type

---

## CAN Message Types

Message type is encoded in `rx_frame.data[0]`.

### `CONNECT`

* Indicates a connection event
* Currently logs reception only

```cpp
CONNECT
```

---

### `CONTROLS`

Updates gameplay-related states from CAN.

**Expected Data Format:**

| Byte | Description               |
| ---- | ------------------------- |
| 0    | Message type (`CONTROLS`) |
| 1    | `player_id`               |
| 2    | `force_stop`              |
| 3    | `boost_active`            |
| 4    | `slow_mode`               |

**Behavior:**

* Validates player ID
* Updates `player[idx].canRecv`
* Uses semaphore for thread safety

**Debug Output Example:**

```
id: 1, force_stop: 0, boost_active: 1, is_slowed: 0
```

---

### Unknown Message Types

* Logged as an error
* Safely ignored

---

## Thread Safety

All shared player data access is protected using:

```cpp
xSemaphoreTake(playerMutex, portMAX_DELAY);
xSemaphoreGive(playerMutex);
```

This ensures safe interaction between:

* CAN bus tasks
* Controller input tasks
* ESP-NOW sender tasks


---

