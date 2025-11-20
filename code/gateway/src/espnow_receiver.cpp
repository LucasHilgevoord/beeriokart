#include "espnow_receiver.h"
#include <esp_now.h>
#include <WiFi.h>
#include "data_model.h"

void onDataReceivedInternal(const uint8_t* mac, const uint8_t* data, int len) {
    if (len == sizeof(KartControllerData)) {
        KartControllerData receivedData;
        memcpy(&receivedData, data, sizeof(KartControllerData));
        Serial.print("Received | LX: "); Serial.print(receivedData.joystick_x);
        Serial.print(" LY: "); Serial.print(receivedData.joystick_y);
        Serial.print(" Throttle: "); Serial.print(receivedData.throttle);
        Serial.print(" Horn: "); Serial.print(receivedData.horn);
        Serial.print(" Item: "); Serial.print(receivedData.item);
        Serial.print(" ID: "); Serial.print(receivedData.id);
        Serial.println();
    }
}

void setupEspNowReceiver() {
    WiFi.mode(WIFI_STA);
    if (esp_now_init() != ESP_OK) {
        return;
    }
    esp_now_register_recv_cb(onDataReceivedInternal);
}

void onDataReceived(const void* data, size_t len) {
}