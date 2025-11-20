// data_model.h
#pragma once

struct KartControllerData {
    float joystick_x;
    float joystick_y;
    float throttle;
    bool horn;
    int id;
    bool item;
};

struct CarCommand {
    float rotation;
    float throttle;
    bool boost;
    bool horn;
    int id;
    bool force_stop;
};
