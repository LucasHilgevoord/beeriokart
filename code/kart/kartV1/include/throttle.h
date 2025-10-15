#ifndef THROTTLE_H
#define THROTTLE_H

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <esp_log.h>
#include <driver/ledc.h>
#include <driver/gpio.h>
#include <stdint.h>

// DRV8833 Motor Driver Configuration
#define THROTTLE_AIN1_PIN       11   // Motor A Input 1
#define THROTTLE_AIN2_PIN       10   // Motor A Input 2
#define THROTTLE_EEP_PIN        8    // DRV8833 Enable/Sleep pin (active HIGH)
#define THROTTLE_PWM_TIMER      LEDC_TIMER_1
#define THROTTLE_PWM_MODE       LEDC_LOW_SPEED_MODE
#define THROTTLE_PWM_CHANNEL_1  LEDC_CHANNEL_1  // AIN1 PWM channel
#define THROTTLE_PWM_CHANNEL_2  LEDC_CHANNEL_2  // AIN2 PWM channel
#define THROTTLE_PWM_FREQUENCY  20000  // 20kHz PWM frequency - FIXED
#define THROTTLE_PWM_RESOLUTION LEDC_TIMER_10_BIT  // 10-bit resolution (0-1023)

// Throttle limits and behavior - ADJUSTED for better motor response
#define THROTTLE_MAX_DUTY       1023    // Full power available
#define THROTTLE_MIN_DUTY       0       // Minimum PWM duty cycle (0%)
#define THROTTLE_DEADZONE       5       // Reduced deadzone
#define THROTTLE_BRAKE_DUTY     768     // 75% duty for braking
#define THROTTLE_STARTUP_DUTY   300     // Higher startup duty to overcome friction

// Acceleration and deceleration parameters - BALANCED for responsive but safe control
#define THROTTLE_ACCEL_STEP     30      // Fast but controlled acceleration
#define THROTTLE_DECEL_STEP     20      // Fast deceleration
#define THROTTLE_BRAKE_STEP     30      // Fast braking
#define THROTTLE_UPDATE_RATE_MS 10      // Keep fast update rate
#define THROTTLE_TASK_DELAY_MS  10      // Throttle task update rate

// Power saving timeout
#define THROTTLE_IDLE_TIMEOUT_MS 5000   // Turn off motor after 5 seconds idle

// Motor states
typedef enum {
    MOTOR_STATE_STOP,
    MOTOR_STATE_FORWARD,
    MOTOR_STATE_REVERSE,
    MOTOR_STATE_BRAKE,
    MOTOR_STATE_COAST
} motor_state_t;

// Throttle message structure
typedef struct {
    int16_t throttle_percent;  // Throttle percentage: -100 to +100
    bool emergency_brake;      // Emergency brake flag
    uint32_t timestamp;        // Timestamp for debugging
} throttle_message_t;

// Motor control structure
typedef struct {
    motor_state_t current_state;
    motor_state_t target_state;
    int16_t current_throttle;   // Current throttle percentage
    int16_t target_throttle;    // Target throttle percentage
    uint16_t current_duty;      // Current PWM duty cycle
    uint16_t target_duty;       // Target PWM duty cycle
    bool brake_active;          // Active braking flag
} motor_control_t;

// Message queue configuration
#define THROTTLE_QUEUE_SIZE 10

// Global queue handle
extern QueueHandle_t throttle_queue;

// Function prototypes
void TaskThrottle(void *pvParameters);
void throttle_init(void);
void throttle_send_command(int16_t throttle_percent);
void throttle_emergency_brake(void);
void throttle_set_motor_state(motor_state_t state, uint16_t duty);
void throttle_smooth_control(void);
uint16_t throttle_percent_to_duty(int16_t percent);
motor_state_t throttle_determine_state(int16_t throttle_percent);

#endif // THROTTLE_H
