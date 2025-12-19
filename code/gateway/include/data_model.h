#ifndef DATA_MODEL_H
#define DATA_MODEL_H
#include <cstdint>
#include "config.h"

struct PS4ControllerData {
    float joystick_x;
    float joystick_y;
    float throttle;
    bool horn;
    int player_id;
    bool item;
};

struct KartCommand {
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
    bool item_btn;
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
    PS4ControllerData controllerData;
    sendControls canSender;
    receiveControls canRecv;
    KartCommand senderData;
};

enum MessageType {
    CONNECT = 1,
    CONTROLS = 2,
};

extern PS4ControllerData controllerData;
extern Players player[MAX_PLAYERS];
extern receiveControls canRecv;
extern sendControls canSender;

#endif