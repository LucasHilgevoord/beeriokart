#pragma once

struct ControllerData {
    float joystick_x;
    float joystick_y;
    float throttle;
    bool horn;
    uint8_t id;
    bool item;
};

struct CarCommand {
    float rotation;
    float throttle;
    bool boost;
    bool horn;
    uint8_t id;
    bool force_stop;
};

