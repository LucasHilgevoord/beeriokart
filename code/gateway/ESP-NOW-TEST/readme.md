
# ESP-NOW Sender (ESP32)

This project demonstrates how to use **ESP-NOW** on an ESP32 to send structured data packets to one or more receiver devices. It is based on the official Espressif examples and community implementations, adapted into a simple C++ class (`ESPNOW_SENDER`) for easier reuse.

---

## 📂 Project Structure

```
.
├── EspNow.h          # Header file defining ESPNOW_SENDER class & data struct
├── main.cpp          # Main application (shown in this repo)
└── README.md         # Project documentation
```

---

## 📡 How It Works

1. **Initialization**

   * `wifi_init()` sets up Wi-Fi in station mode.
   * `esp_now_init()` enables ESP-NOW.

2. **Peer Setup**

   * `setup_connection()` registers each receiver using its MAC address.

3. **Message Sending**

   * `send_message()` builds and sends a `ControllerData_T` struct.
   * Retries are handled by ESP-NOW; errors are logged if transmission fails.

4. **Loop**

   * Every 2 seconds, messages are sent to all registered receivers.

---

# ESP-NOW Receiver (ESP32)

This project demonstrates how to use **ESP-NOW** on an ESP32 to receive structured data packets sent from another ESP32 device (the **sender**). It is based on the official Espressif examples and community implementations, wrapped into a simple C++ class (`ESPNOW_RECEIVER`) for easier reuse.

---

## 📂 Project Structure

```
.
├── EspNow.h          # Header file defining ESPNOW_RECEIVER class & data struct
├── main.cpp          # Main application (shown in this repo)
└── README.md         # Project documentation
```

---

## 📡 How It Works

1. **Initialization**

   * `wifi_init()` sets up Wi-Fi in station mode.
   * `esp_now_init()` enables ESP-NOW.

2. **Receiving Messages**

   * `esp_now_register_recv_cb()` sets `receive_message` as the callback.
   * On every incoming packet, the data is:

     * Copied into a `ControllerData_T` struct
     * Printed to the serial monitor with sender MAC and field values

---

## 📖 Example Output

When receiving data, you’ll see logs like:

```
Received data from 10:51:DB:8E:85:E4
ID: 1, X: 120.50, Y: 10.00, Throttle: 30.50, Claxon: ON
```

---
