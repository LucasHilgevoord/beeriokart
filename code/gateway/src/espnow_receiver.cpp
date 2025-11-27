#include "espnow_receiver.h"
#include <esp_now.h>
#include "network_config.h"
#include <WiFi.h>
#include "data_model.h"

EspnowReceiver receiver;

void onDataReceivedInternal(const uint8_t* mac, const uint8_t* data, int len) {
    if (len == sizeof(KartControllerData)) {
        memcpy(&receiver.receivedData, data, sizeof(CarCommand));
        receiver.hasReceived = true;
    }
}

void EspnowReceiver::setup() {
    WiFi.mode(WIFI_STA);

    if (esp_now_init() != ESP_OK) {
        return;
    }
        if (esp_now_register_recv_cb(esp_now_recv_cb_t(onDataReceivedInternal)) != ESP_OK) {
            Serial.print("ESPNOW is not initialized");
            return;
    }




}

void EspnowReceiver::onDataReceived(const void* data, size_t len) {
}

void EspnowReceiver::printReceived() {
        Serial.print("Received | Rotation: "); Serial.print(receiver.receivedData.rotation);
        Serial.print(" Throttle: "); Serial.print(receiver.receivedData.throttle);
        Serial.print(" Horn: "); Serial.print(receiver.receivedData.horn);
        Serial.print(" Item: "); Serial.print(receiver.receivedData.boost);
        Serial.print(" ID: "); Serial.print(receiver.receivedData.playerId);
        Serial.print(" ForceStop "); Serial.print(receiver.receivedData.force_stop);
        Serial.println();

}