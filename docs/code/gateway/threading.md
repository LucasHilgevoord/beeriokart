
# Threads & Thread Safety

This document describes the **FreeRTOS tasks** used in the project and how **thread safety** is enforced when accessing shared data.

---

## Task Overview

The system runs multiple FreeRTOS tasks concurrently. Each task has a clearly defined responsibility and communicates indirectly through shared data structures.

| Task             | Core   | Priority | Purpose                     |
| ---------------- | ------ | -------- | --------------------------- |
| `TaskPS4`        | Core 1 | 1        | Read PS4 controller input   |
| `TaskCanbusSend` | Core 0 | 5        | Send & receive CAN messages |
| `TaskEspNow`     | Core 1 | 10       | Send ESP-NOW control data   |

---

## Shared Data & Critical Sections

### Shared Resource: `player[]`

```cpp
Players player[MAX_PLAYERS];
```

This structure is shared across **all tasks** and contains:

* Controller input data
* CAN bus receive data
* CAN bus sender data
* ESP-NOW sender data

---

## Thread Safety Mechanism

### Mutex: `playerMutex`

```cpp
SemaphoreHandle_t playerMutex;
```

* Implemented as a **FreeRTOS mutex**
* Provides mutual exclusion for all accesses to `player[]`
* Prevents:

  * Data races
  * Partial writes
  * Inconsistent state reads

### Creation

```cpp
playerMutex = xSemaphoreCreateMutex();
```

### Mutex Usage

To maintain thread safety, the following rules needs to be followed:

1. Every access to `player[]` must be protected
2. Mutex must be:

   * Taken before
   * Released after

4. Mutex must never be taken recursively

To use the mutex and make the data thread same we have to change the data inside the semaphore like this:

```cpp
xSemaphoreTake(playerMutex, portMAX_DELAY);

xSemaphoreGive(playerMutex);
```

Another example is the following:


```cpp
if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
{
    // Read or write shared player data
    xSemaphoreGive(playerMutex);
}
```
---
## Task Responsibilities & Safety Rules


### Task: `TaskPS4`

#### Role

* Updates PS4 controller state

#### Access Pattern

* **Writes** controller-related data inside `player[]`
* Does **not** directly send data

#### Thread Safety

* Any write to shared player data must be guarded by the mutex

---

### Task: `TaskCanbusSend`

#### Role

* Sends CAN messages
* Receives CAN messages
* Updates CAN receive state

#### Access Pattern

* **Reads** controller input
* **Writes** CAN receive data

#### Thread Safety

* Uses `playerMutex` to:

  * Read controller state
  * Update `canRecv` safely

#### Notes

* Medium priority
* Runs independently from ESP-NOW

---

### Task: `TaskEspNow`

#### Role

* Combines controller + CAN data
* Sends ESP-NOW packets

#### Access Pattern

* **Reads** controller data
* **Reads** CAN receive state
* **Writes** ESP-NOW sender state

#### Thread Safety

* every place we change data and send data is guarded by the `playerMutex`
* This prevents sending partially updated data


#### Notes

* Highest priority
* Needs to send a lot data to control karts
* Skips send if data unchanged




