#include "espnow_sender.h"

#include <Arduino.h>
#include <esp_now.h>
#include <WiFi.h>
#include "data_model.h"
#include "PS4Handler.h"
#include "network_config.h"
#include "config.h"
#include <algorithm>

EspnowSender sender;

bool EspnowSender::addEspNowPeer(const uint8_t address[6])
{
    esp_now_peer_info_t peerInfo = {};
    memcpy(peerInfo.peer_addr, address, 6);
    peerInfo.channel = NetworkConfig::CHANNEL;
    peerInfo.encrypt = NetworkConfig::ENCRYPT;

    return esp_now_add_peer(&peerInfo) == ESP_OK;
}

void EspnowSender::setup()
{
    WiFi.mode(WIFI_STA);

    if (esp_now_init() != ESP_OK)
    {
        Serial.println("Error initializing ESP-NOW!");
        return;
    }

    int successCount = 0;
    for (size_t i = 0; i < NetworkConfig::PEER_COUNT; ++i)
    {
        if (addEspNowPeer(NetworkConfig::PEER_ADDRESSES[i]))
        {
            Serial.printf("ESP-NOW peer %u added\n", (unsigned)i);
            successCount++;
        }
        else
        {
            Serial.printf("Failed to add peer %u\n", (unsigned)i);
        }
    }
    Serial.printf("ESP-NOW initialized with %d peers\n", successCount);
}

void EspnowSender::sendControllerDataToPeer(size_t peerIndex, const PS4ControllerData &data, int i)
{
    // Get canbus received config like if its boosting
    // Get ps4 controller data
    // Compute together to make sender data

    if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
    {
        Players &playerRef = player[i];
        KartCommand &senderData = playerRef.senderData;
        PS4ControllerData &controllerData = playerRef.controllerData;

        float magnitude = sqrt(controllerData.joystick_x * controllerData.joystick_x + controllerData.joystick_y * controllerData.joystick_y);
        float rotation = controllerData.joystick_x * magnitude;

        senderData.player_id = controllerData.player_id;
        senderData.rotation = roundf(rotation * 100) / 100;
        senderData.rotation = clamp(senderData.rotation, -1.0, 1.0);
        senderData.throttle = controllerData.throttle;
        senderData.horn = controllerData.horn;
        senderData.force_stop = playerRef.canRecv.force_stop;
        senderData.slow_mode = playerRef.canRecv.slow_mode;
        senderData.boost = playerRef.canRecv.boost_active;

        if (!ps4.hasChanged(senderData, lastSentData[i]))
        {
            xSemaphoreGive(playerMutex);
            return;
        }
        lastSentData[i] = senderData;
        
        // Set LED color based on player ID from config
        if (i < MAX_PLAYERS) {
            senderData.led_r = PLAYER_COLORS[i].r;
            senderData.led_g = PLAYER_COLORS[i].g;
            senderData.led_b = PLAYER_COLORS[i].b;
        } else {
            senderData.led_r = 255;
            senderData.led_g = 255;
            senderData.led_b = 255;
        }
        
        Serial.printf("P%d: Rotation=%f thr=%.2f horn=%d boost=%d, force=%d, slowed=%d\n",
                    senderData.player_id,
                    senderData.rotation,
                    senderData.throttle,
                    senderData.horn,
                    senderData.boost,
                    senderData.force_stop,
                    senderData.slow_mode);

        if (peerIndex >= NetworkConfig::PEER_COUNT)
        {
            Serial.printf("sendControllerDataToPeer: invalid peerIndex %u\n", (unsigned)peerIndex);
            return;
        }

        esp_err_t result = esp_now_send(
            NetworkConfig::PEER_ADDRESSES[peerIndex],
            reinterpret_cast<const uint8_t *>(&player[i].senderData),
            sizeof(KartCommand)
        );
        
        if (result != ESP_OK)
            Serial.printf("ESP-NOW send failed to peer %u, err=%d\n", (unsigned)peerIndex, result);

        xSemaphoreGive(playerMutex);
    }
}

void EspnowSender::sendControllerDataToAll(const PS4ControllerData &data)
{
    for (size_t i = 0; i < NetworkConfig::PEER_COUNT; ++i)
    {
        // sendControllerDataToPeer(i, data);
    }
}