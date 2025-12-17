#ifndef CONFIG_H
#define CONFIG_H
#include <cstdint>

struct PlayerColor {
    uint8_t r;
    uint8_t g;
    uint8_t b;
};

// MAC addresses of kart peers
const uint8_t PEER_MAC_ADDRESSES[][6] = {
    // {0xF0, 0xF5, 0xBD, 0x6E, 0x4F, 0xC0},   // Green Kart
    {0xF0, 0xF5, 0xBD, 0x6E, 0x4F, 0xDC},   // Blue Kart (CORRECT)
    // {0xF0, 0xF5, 0xBD, 0x6E, 0x4F, 0xC4},   // Purple Kart
    // {0xF0, 0xF5, 0xBD, 0x6E, 0x4F, 0xD4},   // Orange Kart
};
const size_t NUM_PEERS = sizeof(PEER_MAC_ADDRESSES) / sizeof(PEER_MAC_ADDRESSES[0]);

const int MAX_PLAYERS = 4;
const PlayerColor PLAYER_COLORS[] = {
    {0, 255, 0},    // Green
    {0, 0, 255},    // Blue
    {128, 0, 128},  // Purple
    {255, 165, 0}   // Orange
};
#endif