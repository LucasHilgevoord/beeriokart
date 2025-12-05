// network_config.h
#pragma once

#include <stdint.h>
#include <stddef.h>

namespace NetworkConfig {
    static constexpr uint8_t PEER_ADDRESSES[][6] = {
        {0xD0, 0xCF, 0x13, 0x09, 0x62, 0xDC}
    };

    static constexpr size_t PEER_COUNT = sizeof(PEER_ADDRESSES) / sizeof(PEER_ADDRESSES[0]);

    static constexpr uint8_t CHANNEL = 0;
    static constexpr bool ENCRYPT = false;
}