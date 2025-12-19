#ifndef STEERING_H
#define STEERING_H

#ifdef __cplusplus
extern "C" {
#endif

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <esp_log.h>
#include <driver/ledc.h>
#include <stdint.h>

// Servo configuration
#define STEERING_SERVO_PIN      GPIO_NUM_13  // Change this to your actual GPIO pin
#define SERVO_PWM_TIMER         LEDC_TIMER_0
#define SERVO_PWM_MODE          LEDC_LOW_SPEED_MODE
#define SERVO_PWM_CHANNEL       LEDC_CHANNEL_0
#define SERVO_PWM_FREQUENCY     50  // 50Hz for servo
#define SERVO_PWM_RESOLUTION    LEDC_TIMER_14_BIT
#define STEERING_TASK_DELAY_MS  10  // Steering task update rate (Increased from 20Hz to 100Hz)

// Servo pulse width settings (microseconds) for SG90 9g servo
#define SERVO_MIN_PULSE_WIDTH   500   // 0.5ms for full left (-90 deg)
#define SERVO_MAX_PULSE_WIDTH   2400  // 2.4ms for full right (+90 deg) - Reduced from 2500 to prevent grinding
#define SERVO_CENTER_PULSE_WIDTH 1500 // 1.5ms for center

// Angle limits - REDUCED for less aggressive steering
#define STEERING_MAX_ANGLE  35   // degrees right (was 80)
#define STEERING_MIN_ANGLE  -35  // degrees left (was -80)
#define STEERING_INVERTED   1    // Set to 1 to invert steering direction, 0 for normal

// Message queue configuration
#define STEERING_QUEUE_SIZE 10

// Steering message structure
typedef struct {
    int16_t angle;        // Steering angle: -90 to +90 degrees
    uint32_t timestamp;   // Timestamp for debugging
} steering_message_t;

// Global queue handle
extern QueueHandle_t steering_queue;


// Function prototypes
void TaskSteering(void *pvParameters);
void steering_init(void);
void steering_set_angle(int16_t angle);
void steering_send_command(int16_t angle);

#ifdef __cplusplus
}
#endif

#endif // STEERING_H
