# 🏎️ Embedded Kart Firmware V2

![PlatformIO](https://img.shields.io/badge/Platform-PlatformIO-orange)
![Framework](https://img.shields.io/badge/Framework-ESP--IDF-blue)
![OS](https://img.shields.io/badge/OS-FreeRTOS-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

High-performance firmware for an ESP32-S3 based RC Kart, featuring low-latency ESP-NOW communication, smooth motor control, and real-time multitasking via FreeRTOS.

## 📋 Table of Contents
- [Overview](#overview)
- [Architecture & Diagrams](#architecture--diagrams)
- [Hardware Architecture](#hardware-architecture)
  - [Pinout](#pinout)
  - [Power System](#power-system)
- [Software Architecture](#software-architecture)
  - [FreeRTOS Tasks](#freertos-tasks)
  - [Communication Protocol](#communication-protocol)
- [Configuration](#configuration)
- [Getting Started](#getting-started)
- [Troubleshooting](#troubleshooting)

## 🔍 Overview

This project implements the control firmware for a remote-controlled kart. It handles:
- **Low-latency control**: utilizing ESP-NOW for ~2ms response times.
- **Precision Steering**: Mapped servo control with range limiting.
- **Advanced Motor Control**: Smooth acceleration/deceleration curves, boost mode, and active braking using the DRV8833 driver.
- **Status Indication**: RGB LED feedback for system state and connectivity.

## 🏗️ Architecture & Diagrams

### System Architecture
![Kart Architecture](../../assets/diagrams/kart/kart_architecture.png)

### Schematic
![Kart Schematic](../../assets/diagrams/kart/kart_schematic.png)

## 🛠️ Hardware Architecture

### Components
*   **MCU**: ESP32-S3-WROOM-1 Module
*   **Motor Driver**: DRV8833 Dual H-Bridge (Battery powered)
*   **Voltage Regulator**: Step-Up Converter (Battery -> 5V)
*   **Servo**: SG90 Micro Servo (or compatible)
*   **Power**: 3.7V - 4.2V LiPo Battery

### Pinout

| Component | Pin Function | GPIO | Notes |
|-----------|--------------|------|-------|
| **Motor** | AIN1 (PWM) | `GPIO 11` | PWM Output 1 |
| | AIN2 (PWM) | `GPIO 10` | PWM Output 2 |
| | EEP (Standby) | `GPIO 8` | Active HIGH to enable driver |
| **Steering** | Servo PWM | `GPIO 13` | 50Hz PWM signal |
| **LED** | Neopixel | `GPIO 48` | Onboard RGB LED |
| **Power** | VCC | - | Direct battery connection |
| | GND | - | Common ground |

### Power Systemfrom a single cell LiPo battery (1S). A step-up converter is used between the battery and ESP32 to boost voltage to 5V
The drive system operates directly from a single cell LiPo battery (1S).
- **Nominal Voltage**: 3.7V
- **Max Voltage**: 4.2V
- **Safe Cutoff**: 3.0V (Manual monitoring required)
- **Idle Current**: ~90mA
- **Full Load**: ~2A

## 💻 Software Architecture

The firmware is built on **ESP-IDF** using **FreeRTOS** to manage concurrent tasks.

### FreeRTOS Tasks

| Task | Priority | Core | Description |
|------|:--------:|:----:|-------------|
| **Communication** | 9 (High) | 1 | Handles ESP-NOW packets and parses `CarCommand` data |
| **Throttle** | 8 | 1 | Manages motor ramping, direction, and safety stops |
| **Steering** | 7 | 0 | Updates servo position ensuring smooth turning |
| **LED** | 1 (Low) | 0 | Updates status indication visuals |

### Communication Protocol

Control data is received via **ESP-NOW**. The payload structure is defined as:

```cpp
typedef struct {
    float rotation;    // -1.0 (Left) to +1.0 (Right)
    float throttle;    // -1.0 (Reverse) to +1.0 (Forward)
    bool boost;        // True enables Max Power
    bool horn;         // Auxiliary function
    int player_id;     // Transmitter ID
    bool force_stop;   // Emergency brake
    bool slow_mode;    // Speed limiter
    uint8_t led_r;     // LED Red (0-255)
    uint8_t led_g;     // LED Green (0-255)
    uint8_t led_b;     // LED Blue (0-255)
} CarCommand;
```

### Motor Control Logic
The `throttle.cpp` module implements "Smooth Control":
- **Acceleration**: Linearly ramps duty cycle to prevent current spikes.
- **Deceleration**: Ramps down faster than acceleration for responsive stopping.
- **Deadzone**: Ignores small joystick fluctuations.
- **Safety**: Automatically stops motor if communication is lost (timeout).

## ⚙️ Configuration

Key settings can be adjusted in the header files:

**`throttle.h`**
*   `THROTTLE_DEFAULT_MAX_DUTY`: Standard top speed (0-1023).
*   `THROTTLE_BOOST_MAX_DUTY`: Boost mode top speed.
*   `THROTTLE_ACCEL_STEP`: Formatting acceleration curve steepness.

**`steering.h`**
*   `STEERING_MAX_ANGLE`: Maximum turning angle (degrees).
*   `STEERING_INVERTED`: Set to `1` to reverse servo direction.

**`communication.h`**
*   `ESPNOW_CHANNEL`: WiFi channel (Must match transmitter).

## 🚀 Getting Started

### Prerequisites
1.  **VS Code**
2.  **PlatformIO** Extension installed.

### Build & Flash
1.  Open the project folder in VS Code.
2.  Connect the ESP32-S3 via USB.
3.  Click the **PlatformIO logo** in the sidebar.
4.  Run **"Default" -> "Upload"**.

### Usage
1.  Power on the Kart.
2.  The Onboard LED will initialize.
3.  Turn on your Controller/Gateway.
4.  Once paired via ESP-NOW, steering and throttle will respond immediately.

## 🔧 Troubleshooting

| Symptom | Probable Cause | Solution |
|---------|----------------|----------|
| **Motor not moving** | Battery Low | Check battery voltage (>3.5V). |
| | EEP Pin Low | Check connection on GPIO 8. |
| **Servo jittering** | Power Noise | Ensure servo ground is solid. |
| **No Response** | Wrong MAC/Channel | Verify `communication.cpp` settings match transmitter. |
| **Brownout/Reset** | Voltage Sag | Battery C-rating too low or battery empty. |
