# Architecture & Tasks

## Overview
The gateway uses FreeRTOS tasks to keep input handling, CAN bus messaging, and ESP-NOW transmission running in parallel. Shared state lives in the `player` array and is protected by `playerMutex`.

## Task layout
| Task | Core | Priority | Responsibility |
| ---- | ---- | -------- | -------------- |
| `TaskPS4` | 1 | 1 | Polls Bluepad32 and updates `player[i].controllerData`. |
| `TaskCanbusSend` | 0 | 5 | Sends item button states and reads CAN responses. |
| `TaskEspNow` | 1 | 10 | Builds and sends `KartCommand` packets to karts. |

## Runtime flow
1. `TaskPS4` polls controllers and writes normalized input to `player[i].controllerData`.
2. `TaskCanbusSend` sends button state and listens for kart flags like boost or force stop.
3. `TaskEspNow` merges controller data and CAN flags into `KartCommand` and transmits it.

## Feature flags
`UseCanbus`, `useSender`, and `useReceiver` in `main.cpp` toggle which subsystems start on boot.
