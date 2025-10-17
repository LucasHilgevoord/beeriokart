#include "espnow_sender.h"
#include <esp_now.h>
#include <WiFi.h>
#include "data_model.h"

static uint8_t peerAddress[] = {0xB0, 0xA7, 0x32, 0xDE, 0x1C, 0xB8};

void setupEspNowSender() {
    WiFi.mode(WIFI_STA);
    if (esp_now_init() != ESP_OK) {
        return;
    }
    esp_now_peer_info_t peerInfo = {};
    memcpy(peerInfo.peer_addr, peerAddress, 6);
    peerInfo.channel = 0;
    peerInfo.encrypt = false;
    esp_now_add_peer(&peerInfo);
}

void sendControllerData(const void* data, size_t len) {
    esp_now_send(peerAddress, (const uint8_t*)data, len);
}
