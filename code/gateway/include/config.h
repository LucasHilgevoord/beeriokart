#ifndef CONFIG_H
#define CONFIG_H

#include <cstdint>

const int NUM_PLAYERS = 1;

struct PlayerColor {
    uint8_t r;
    uint8_t g;
    uint8_t b;
};

const PlayerColor PLAYER_COLORS[] = {
    {0, 255, 0},
    {0, 0, 255},
    {128, 0, 128},
    {255, 165, 0}
};

const uint8_t PEER_MAC_ADDRESSES[][6] = {
    {0xF0, 0xF5, 0xBD, 0x6E, 0x4F, 0xDC}  // Peer 1
};

const size_t NUM_PEERS = sizeof(PEER_MAC_ADDRESSES) / sizeof(PEER_MAC_ADDRESSES[0]);

#endif