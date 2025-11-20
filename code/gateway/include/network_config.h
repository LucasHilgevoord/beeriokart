// network_config.h
#pragma once

#include <stdint.h>
#include <stddef.h>

namespace NetworkConfig {
    static constexpr uint8_t PEER_ADDRESSES[][6] = {
        {0xB0, 0xA7, 0x32, 0xDE, 0x1C, 0xB8},
        {0xB1, 0xA7, 0x32, 0xDE, 0x1C, 0xB8},
    };

    static constexpr size_t PEER_COUNT = sizeof(PEER_ADDRESSES) / sizeof(PEER_ADDRESSES[0]);

    static constexpr uint8_t CHANNEL = 0;
    static constexpr bool ENCRYPT = false;
}