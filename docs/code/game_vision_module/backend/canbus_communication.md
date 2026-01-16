# Pi Canbus Communication

## Overview

For the Beerio Kart project, communication with the gateway is handled using a **CAN bus interface**.
The `CanBus` class acts as the central communication layer between the **game logic** and the **Gateway logic**.

The module is designed to be **thread-safe** and **async-compatible**. Incoming CAN messages are received in a **background thread**, passed through a **thread-safe queue**, and then applied to the game state from within the **async game loop**. Outgoing CAN messages are sent directly from game logic and are safe to call from any context.

A singleton pattern is used to guarantee that only **one CAN bus interface** exists at runtime.

---

## Initialization

The CAN bus is initialized automatically when the `CanBus` singleton is created.

| Attribute       | Type            | Description                                            |
| --------------- | --------------- | ------------------------------------------------------ |
| interface       | str             | CAN interface used by SocketCAN (default: `socketcan`) |
| channel         | str             | CAN device name (default: `can0`)                      |
| send_fmt        | str             | Struct format for sending messages                     |
| recv_fmt        | str             | Struct format for receiving messages                   |
| stop_event      | threading.Event | Signals background thread to terminate                 |
| start_event     | threading.Event | Controls pause / resume of receiving                   |
| last_recv_state | dict            | Filters duplicate incoming states                      |

---

## Message Types

CAN messages use a simple enum-based protocol.

```python
class MessageType(IntEnum):
    CONNECT = 1
    CONTROLS = 2
```

| Type     | Description                         |
| -------- | ----------------------------------- |
| CONNECT  | Initial handshake with CAN hardware |
| CONTROLS | Player control state update         |

---

## Threading Model

### Background Thread

A dedicated daemon thread is used for CAN message reception:

* Runs `receive_message()`
* Performs blocking CAN reads
* Never touches game state directly

### Async Game Loop

* Runs in the main asyncio event loop
* Periodically processes queued CAN messages
* Has exclusive write access to game objects

### Synchronization Strategy

| Mechanism       | Purpose                        |
| --------------- | ------------------------------ |
| ThreadSafeBus   | Safe CAN access across threads |
| Queue           | Thread-safe message passing    |
| threading.Event | Start / pause / stop control   |

No explicit locks are required beyond the queue.

---

## Public Methods

### connect() → bool

Attempts to establish communication with the CAN bus.

**Behavior:**

* Sends a `CONNECT` message
* Returns `True` if the message was sent successfully

---

### send_controls(player: Player) → bool

Sends the current control state of a player over CAN.

**Parameters:**

| Name   | Type   | Description                              |
| ------ | ------ | ---------------------------------------- |
| player | Player | Player whose state should be transmitted |

**Encoded Fields:**

* Player ID
* Force stop state
* Boost state
* Slow mode state

This method is thread-safe and safe to call from async code.

---

### start()

Resumes CAN message processing after a pause.

---

### pause()

Temporarily suspends CAN receive processing without shutting down hardware.

---

### stop()

Stops CAN message processing and shuts down the CAN interface.

This method should be called during application shutdown.

---

## CAN Receive Handling

### receive_message(q: Queue)

This method is intended to run only in the background thread.

**Responsibilities:**

* Poll the CAN bus
* Decode incoming messages
* Ignore unchanged states
* Push meaningful updates into a queue

**Output Format (Queue):**

```python
(player_id: int, item_button: bool)
```

---

## Canbus Processing

### compute_canbus_received()

This method runs in the async game loop and applies CAN updates to the game state.

**Responsibilities:**

* Non-blocking queue read
* Validate player ID
* Update player input state

**Behavior:**

* If no message is available, returns immediately
* Only the game loop mutates player objects


---

## Running in a Thread

### run()

The CAN bus is integrated into the game controller as follows:

1. Switch to initialization state
2. Start CAN receive thread
3. Enter async update loop
4. Process CAN input during state updates

The CAN receive thread is started once and runs independently until shutdown.

---

## Shutdown Behavior

### stop()

During shutdown:

1. CAN receive thread is signaled to exit
2. CAN hardware is shut down
3. Background thread is joined with a timeout
4. Game loop continues cleanly

This prevents resource leaks and undefined behavior.

---

## Thread Safety Guarantees

* CAN I/O is isolated to one background thread
* Game state is modified only from the async loop
* Cross-thread communication uses a thread-safe queue
* No shared mutable state across threads

---

