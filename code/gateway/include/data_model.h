#ifndef DATA_MODEL_H
#define DATA_MODEL_H
#include "config.h"

struct KartControllerData {
    float joystick_x;
    float joystick_y;
    float throttle;
    bool horn;
    int playerId;
    bool item;
};

struct CarCommand {
    float rotation;
    float throttle;
    bool boost;
    bool horn;
    int playerId;
    bool force_stop;
};

struct sendControls
{
    int playerId;
    bool itemBtn;
};

struct receiveControls
{
    int playerId;
    bool forceStop;
    bool boostActive;
};


struct Players
{
    KartControllerData controllerData;
    sendControls canSender;
    receiveControls canRecv;
};



extern KartControllerData controllerData;
extern Players player[NUM_PLAYERS];
extern receiveControls canRecv;
extern sendControls canSender;

#endif