#include "espnow_sender.h"

#include <Arduino.h>
#include <esp_now.h>
#include <WiFi.h>
#include "data_model.h"
#include "network_config.h"

bool addEspNowPeer(const uint8_t address[6])
{
    esp_now_peer_info_t peerInfo = {};
    memcpy(peerInfo.peer_addr, address, 6);
    peerInfo.channel = NetworkConfig::CHANNEL;
    peerInfo.encrypt = NetworkConfig::ENCRYPT;

    return esp_now_add_peer(&peerInfo) == ESP_OK;
}

void setupEspNowSender()
{
    WiFi.mode(WIFI_STA);

    if (esp_now_init() != ESP_OK)
    {
        Serial.println("Error initializing ESP-NOW!");
        return;
    }

    for (size_t i = 0; i < NetworkConfig::PEER_COUNT; ++i)
    {
        if (addEspNowPeer(NetworkConfig::PEER_ADDRESSES[i]))
        {
            Serial.printf("ESP-NOW peer %u added\n", (unsigned)i);
        }
        else
        {
            Serial.printf("Failed to add peer %u\n", (unsigned)i);
        }
    }
}

void sendControllerDataToPeer(size_t peerIndex, const KartControllerData &data)
{
    if (peerIndex >= NetworkConfig::PEER_COUNT)
    {
        Serial.printf("sendControllerDataToPeer: invalid peerIndex %u\n", (unsigned)peerIndex);
        return;
    }

    esp_err_t result = esp_now_send(
        NetworkConfig::PEER_ADDRESSES[peerIndex],
        reinterpret_cast<const uint8_t *>(&data),
        sizeof(KartControllerData));

    if (result != ESP_OK)
    {
        Serial.printf("ESP-NOW send failed to peer %u, err=%d\n", (unsigned)peerIndex, result);
    }
}

void sendControllerDataToAll(const KartControllerData &data)
{
    for (size_t i = 0; i < NetworkConfig::PEER_COUNT; ++i)
    {
        sendControllerDataToPeer(i, data);
    }
}
