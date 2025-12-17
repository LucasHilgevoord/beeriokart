#ifndef THROTTLE_H
#define THROTTLE_H

#ifdef __cplusplus
extern "C" {
#endif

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
#define THROTTLE_DEFAULT_MAX_DUTY 900     // Reduced to 600 (approx 60%) to prevent brownouts/crashes
#define THROTTLE_BOOST_MAX_DUTY   1020     // Boost mode max duty
#define THROTTLE_SLOW_MODE_MAX_DUTY 750    // Slow mode max duty
#define THROTTLE_MIN_DUTY       650       // Minimum PWM duty cycle (0%)
#define THROTTLE_DEADZONE       10      // Reduced deadzone for better response
#define THROTTLE_STARTUP_DUTY   650     // Changed to match MIN_DUTY for linear control

// Acceleration and deceleration parameters - BALANCED for responsive but safe control
#define THROTTLE_ACCEL_STEP     200    // Increased for faster response (was 256 but with 4x faster updates)
#define THROTTLE_DECEL_STEP     400    // Fast deceleration
#define THROTTLE_UPDATE_RATE_MS 20     // Update every 20ms (50Hz) for smoother/faster control (was 80)
#define THROTTLE_TASK_DELAY_MS  10     // Check queue every 10ms (was 80)

// Power saving timeout
#define THROTTLE_IDLE_TIMEOUT_MS 5000   // Turn off motor after 5 seconds idle

// Motor states
typedef enum {
    MOTOR_STATE_STOP,
    MOTOR_STATE_FORWARD,
    MOTOR_STATE_REVERSE,
    MOTOR_STATE_COAST
} motor_state_t;

// Throttle message structure
typedef struct {
    int16_t throttle_percent;  // Throttle percentage: -100 to +100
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
} motor_control_t;

// Message queue configuration
#define THROTTLE_QUEUE_SIZE 10

// Global queue handle
extern QueueHandle_t throttle_queue;


// Function prototypes
void TaskThrottle(void *pvParameters);
void throttle_init(void);
void throttle_send_command(int16_t throttle_percent);
void throttle_set_boost(bool enable);
void throttle_set_force_stop(bool enable);
void throttle_set_slow_mode(bool enable);
void throttle_set_motor_state(motor_state_t state, uint16_t duty);
void throttle_smooth_control(void);
uint16_t throttle_percent_to_duty(int16_t percent);
motor_state_t throttle_determine_state(int16_t throttle_percent);

#ifdef __cplusplus
}
#endif

#endif // THROTTLE_H
