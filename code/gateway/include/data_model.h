#ifndef DATA_MODEL_H
#define DATA_MODEL_H
#include <cstdint>
#include "config.h"

struct KartControllerData {
    float joystick_x;
    float joystick_y;
    float throttle;
    bool horn;
    int player_id;
    bool item;
};

struct CarCommand {
    float rotation;
    float throttle;
    bool boost;
    bool horn;
    int player_id;
    bool force_stop;
    bool slow_mode;
    uint8_t led_r;
    uint8_t led_g;
    uint8_t led_b;
    
};

struct sendControls
{
    int player_id;
    bool itemBtn;
};

struct receiveControls
{
    int player_id;
    bool force_stop;
    bool boost_active;
    bool slow_mode;
};


struct Players
{
    KartControllerData controllerData;
    sendControls canSender;
    receiveControls canRecv;
    CarCommand senderData;
};

enum MessageType {
    CONNECT = 1,
    CONTROLS = 2,
};

extern KartControllerData controllerData;
extern Players player[NUM_PLAYERS];
extern receiveControls canRecv;
extern sendControls canSender;

#endif