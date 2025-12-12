// network_config.h
#pragma once

#include <stdint.h>
#include <stddef.h>
#include "config.h"

namespace NetworkConfig {
    // Use MAC addresses from config.h
    static constexpr const uint8_t (*PEER_ADDRESSES)[6] = PEER_MAC_ADDRESSES;
    static constexpr size_t PEER_COUNT = NUM_PEERS;

    static constexpr uint8_t CHANNEL = 0;
    static constexpr bool ENCRYPT = false;
}