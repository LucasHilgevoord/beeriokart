// network_config.h
#pragma once

#include <stdint.h>
#include <stddef.h>

namespace NetworkConfig {
    static constexpr uint8_t PEER_ADDRESSES[][6] = {
        // {0x00, 0x70, 0x07, 0x1C, 0x69, 0x04}, // esp32 Nick
        {0x00, 0x70, 0x07, 0x1C, 0x69, 0x04}, // Esp32 -s3 Nick
    };

    static constexpr size_t PEER_COUNT = sizeof(PEER_ADDRESSES) / sizeof(PEER_ADDRESSES[0]);

    static constexpr uint8_t CHANNEL = 0;
    static constexpr bool ENCRYPT = false;
}