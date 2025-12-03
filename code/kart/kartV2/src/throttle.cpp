#include "throttle.h"

static const char *TAG = "TaskThrottle";

// Global queue handle
QueueHandle_t throttle_queue = NULL;

static uint16_t current_max_duty = THROTTLE_DEFAULT_MAX_DUTY;

// Motor control state
static motor_control_t motor_control = {
    .current_state = MOTOR_STATE_STOP,
    .target_state = MOTOR_STATE_STOP,
    .current_throttle = 0,
    .target_throttle = 0,
    .current_duty = 0,
    .target_duty = 0
};

static TickType_t last_command_time = 0;

void throttle_init(void) {
    ESP_LOGI(TAG, "Initializing DRV8833 motor driver...");
    
    // Configure GPIO pins for motor control (including EEP enable pin)
    gpio_config_t io_conf = {
        .pin_bit_mask = (1ULL << THROTTLE_AIN1_PIN) | (1ULL << THROTTLE_AIN2_PIN) | (1ULL << THROTTLE_EEP_PIN),
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&io_conf));
    
    // Enable the DRV8833 by setting EEP pin HIGH
    gpio_set_level((gpio_num_t)THROTTLE_EEP_PIN, 1);
    ESP_LOGI(TAG, "DRV8833 enabled via EEP pin (GPIO%d)", THROTTLE_EEP_PIN);
    
    // Small delay to let driver wake up
    vTaskDelay(pdMS_TO_TICKS(10));
    
    // Configure LEDC timer for motor PWM
    ledc_timer_config_t timer_config = {
        .speed_mode = THROTTLE_PWM_MODE,
        .duty_resolution = THROTTLE_PWM_RESOLUTION,
        .timer_num = THROTTLE_PWM_TIMER,
        .freq_hz = THROTTLE_PWM_FREQUENCY,
        .clk_cfg = LEDC_AUTO_CLK
    };
    ESP_ERROR_CHECK(ledc_timer_config(&timer_config));
    
    // Configure LEDC channels for AIN1 and AIN2
    ledc_channel_config_t channel_config_1 = {
        .gpio_num = THROTTLE_AIN1_PIN,
        .speed_mode = THROTTLE_PWM_MODE,
        .channel = THROTTLE_PWM_CHANNEL_1,
        .intr_type = LEDC_INTR_DISABLE,
        .timer_sel = THROTTLE_PWM_TIMER,
        .duty = 0,
        .hpoint = 0
    };
    ESP_ERROR_CHECK(ledc_channel_config(&channel_config_1));
    
    ledc_channel_config_t channel_config_2 = {
        .gpio_num = THROTTLE_AIN2_PIN,
        .speed_mode = THROTTLE_PWM_MODE,
        .channel = THROTTLE_PWM_CHANNEL_2,
        .intr_type = LEDC_INTR_DISABLE,
        .timer_sel = THROTTLE_PWM_TIMER,
        .duty = 0,
        .hpoint = 0
    };
    ESP_ERROR_CHECK(ledc_channel_config(&channel_config_2));
    
    // Initialize motor in stopped state
    throttle_set_motor_state(MOTOR_STATE_STOP, 0);
    
    ESP_LOGI(TAG, "DRV8833 initialized - AIN1: GPIO%d, AIN2: GPIO%d, EEP: GPIO%d", 
             THROTTLE_AIN1_PIN, THROTTLE_AIN2_PIN, THROTTLE_EEP_PIN);
}

void throttle_set_boost(bool enable) {
    static bool last_boost_state = false;
    if (enable == last_boost_state) {
        return;
    }
    last_boost_state = enable;

    if (enable) {
        current_max_duty = THROTTLE_BOOST_MAX_DUTY;
        ESP_LOGI(TAG, "Boost mode ENABLED (Max Duty: %d)", current_max_duty);
    } else {
        current_max_duty = THROTTLE_DEFAULT_MAX_DUTY;
        ESP_LOGI(TAG, "Boost mode DISABLED (Max Duty: %d)", current_max_duty);
    }
}

void throttle_set_motor_state(motor_state_t state, uint16_t duty) {
    // Clamp duty cycle to valid range
    if (duty > current_max_duty) {
        duty = current_max_duty;
    }
    
    // Only log on state/duty changes
    static motor_state_t last_state = (motor_state_t)255;
    static uint16_t last_duty = 9999;
    bool should_log = (state != last_state) || (duty == 0 && last_duty != 0) || (duty == motor_control.target_duty && duty != last_duty);
    
    if (should_log) {
        ESP_LOGI(TAG, "Motor: state=%d duty=%d", state, duty);
        last_state = state;
        last_duty = duty;
    }
    
    switch (state) {
        case MOTOR_STATE_STOP:
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_1, 0));
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_2, 0));
            break;
            
        case MOTOR_STATE_FORWARD:
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_1, duty));
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_2, 0));
            break;
            
        case MOTOR_STATE_REVERSE:
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_1, 0));
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_2, duty));
            break;
            
        case MOTOR_STATE_COAST:
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_1, 0));
            ESP_ERROR_CHECK(ledc_set_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_2, 0));
            break;
    }
    
    // Update duty cycles
    ESP_ERROR_CHECK(ledc_update_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_1));
    ESP_ERROR_CHECK(ledc_update_duty(THROTTLE_PWM_MODE, THROTTLE_PWM_CHANNEL_2));
    
    motor_control.current_state = state;
    motor_control.current_duty = duty;
}

uint16_t throttle_percent_to_duty(int16_t percent) {
    // Convert percentage to duty cycle, applying deadzone
    int16_t abs_percent = (percent < 0) ? -percent : percent;
    
    if (abs_percent < THROTTLE_DEADZONE) {
        return 0;
    }
    
    // Map percentage (5-100) to duty cycle (0-1023)
    // We want 100% input to result in 100% duty cycle (1023)
    // So we map 0-100 to 0-1023
    uint16_t duty = ((abs_percent - THROTTLE_DEADZONE) * current_max_duty) / (100 - THROTTLE_DEADZONE);
    
    // Ensure minimum duty for motor to actually move
    if (duty > 0 && duty < THROTTLE_STARTUP_DUTY) {
        duty = THROTTLE_STARTUP_DUTY;
    }
    
    return duty;
}

motor_state_t throttle_determine_state(int16_t throttle_percent) {
    if (throttle_percent > THROTTLE_DEADZONE) {
        return MOTOR_STATE_FORWARD;
    } else if (throttle_percent < -THROTTLE_DEADZONE) {
        return MOTOR_STATE_REVERSE;
    } else {
        return MOTOR_STATE_STOP;
    }
}

void throttle_smooth_control(void) {
    static bool sleep_logged = false;
    static bool wake_logged = false;
    
    // Power saving: Check for idle timeout
    TickType_t current_time = xTaskGetTickCount();
    if (motor_control.target_throttle == 0 && motor_control.current_duty == 0) {
        if ((current_time - last_command_time) > pdMS_TO_TICKS(THROTTLE_IDLE_TIMEOUT_MS)) {
            // Already in idle state, no need to keep updating
            if (motor_control.current_state == MOTOR_STATE_COAST || motor_control.current_state == MOTOR_STATE_STOP) {
                // Only log once when going to sleep
                if (!sleep_logged) {
                    gpio_set_level((gpio_num_t)THROTTLE_EEP_PIN, 0);  // Put DRV8833 in sleep mode
                    // ESP_LOGI(TAG, "Motor driver put to sleep");
                    sleep_logged = true;
                    wake_logged = false;  // Reset wake flag
                }
                return;
            }
            // Ensure motor is completely stopped to save power
            throttle_set_motor_state(MOTOR_STATE_COAST, 0);
            return;
        }
    } else {
        // Make sure driver is enabled when we have a throttle command
        if (gpio_get_level((gpio_num_t)THROTTLE_EEP_PIN) == 0) {
            gpio_set_level((gpio_num_t)THROTTLE_EEP_PIN, 1);  // Wake up DRV8833
            vTaskDelay(pdMS_TO_TICKS(2)); // Give it time to wake
            if (!wake_logged) {
                // ESP_LOGI(TAG, "Motor driver woken up");
                wake_logged = true;
                sleep_logged = false;  // Reset sleep flag
            }
        }
    }
    
    // If we're already at target state and target duty, don't do anything
    if (motor_control.current_state == motor_control.target_state && 
        motor_control.current_duty == motor_control.target_duty) {
        return; // Already at target, no need to update
    }
    
    // Check if we need to change motor state
    if (motor_control.current_state != motor_control.target_state) {
        // If we are changing direction (e.g. FWD to REV), we MUST ramp down to 0 first
        // to prevent massive current spikes and mechanical shock
        if (motor_control.current_duty > 0) {
            // Decelerate towards 0
            if (motor_control.current_duty > THROTTLE_DECEL_STEP) {
                motor_control.current_duty -= THROTTLE_DECEL_STEP;
            } else {
                motor_control.current_duty = 0;
            }
            
            // Apply the new duty cycle to the CURRENT state
            throttle_set_motor_state(motor_control.current_state, motor_control.current_duty);
            return; // Don't switch state yet, wait until duty is 0
        }
        
        // Once duty is 0, we can safely switch state
        motor_control.current_state = motor_control.target_state;
    }
    
    // Smooth duty cycle adjustment (only when states match)
    if (motor_control.current_duty != motor_control.target_duty) {
        if (motor_control.current_duty < motor_control.target_duty) {
            // Acceleration
            // Jump start: If we are below startup duty and target is above it, jump to startup duty
            // This overcomes static friction immediately instead of slowly ramping up
            if (motor_control.current_duty < THROTTLE_STARTUP_DUTY && motor_control.target_duty >= THROTTLE_STARTUP_DUTY) {
                motor_control.current_duty = THROTTLE_STARTUP_DUTY;
            } else {
                motor_control.current_duty += THROTTLE_ACCEL_STEP;
            }

            if (motor_control.current_duty > motor_control.target_duty) {
                motor_control.current_duty = motor_control.target_duty;
            }
        } else {
            // Deceleration
            if (motor_control.current_duty > THROTTLE_DECEL_STEP) {
                motor_control.current_duty -= THROTTLE_DECEL_STEP;
            } else {
                motor_control.current_duty = 0;
            }
            
            if (motor_control.current_duty < motor_control.target_duty) {
                motor_control.current_duty = motor_control.target_duty;
            }
        }
        
        // Apply the new duty cycle
        throttle_set_motor_state(motor_control.current_state, motor_control.current_duty);
    }
}

void throttle_send_command(int16_t throttle_percent) {
    if (throttle_queue == NULL) {
        ESP_LOGE(TAG, "Throttle queue not initialized");
        return;
    }

    // Clamp throttle to valid range
    if (throttle_percent > 100) {
        throttle_percent = 100;
    } else if (throttle_percent < -100) {
        throttle_percent = -100;
    }
    
    
    // Update last command time for power saving
    last_command_time = xTaskGetTickCount();

    throttle_message_t message = {
        .throttle_percent = throttle_percent,
        .timestamp = last_command_time
    };

    // Use 0 timeout to prevent blocking the WiFi callback
    if (xQueueSend(throttle_queue, &message, 0) != pdTRUE) {
        // ESP_LOGW(TAG, "Throttle queue full");
    }
}

void TaskThrottle(void *pvParameters) {
    ESP_LOGI(TAG, "Starting throttle task");
    
    // Create message queue
    throttle_queue = xQueueCreate(THROTTLE_QUEUE_SIZE, sizeof(throttle_message_t));
    if (throttle_queue == NULL) {
        ESP_LOGE(TAG, "Failed to create throttle queue");
        vTaskDelete(NULL);
        return;
    }

    // Initialize DRV8833 motor driver
    throttle_init();

    throttle_message_t received_message;
    TickType_t last_update = xTaskGetTickCount();
    
    while (1) {
        // Check for new throttle commands
        if (xQueueReceive(throttle_queue, &received_message, pdMS_TO_TICKS(10)) == pdTRUE) {
            motor_control.target_throttle = received_message.throttle_percent;
            motor_control.target_duty = throttle_percent_to_duty(received_message.throttle_percent);
            motor_control.target_state = throttle_determine_state(received_message.throttle_percent);
            
            // ESP_LOGI(TAG, "New throttle command: %d%% (duty: %d, state: %d)", 
            //         received_message.throttle_percent, motor_control.target_duty, motor_control.target_state);
        }
        
        // Update motor control at regular intervals
        TickType_t current_time = xTaskGetTickCount();
        if ((current_time - last_update) >= pdMS_TO_TICKS(THROTTLE_UPDATE_RATE_MS)) {
            throttle_smooth_control();
            last_update = current_time;
        }
        
        // Task delay to prevent CPU hogging
        vTaskDelay(pdMS_TO_TICKS(THROTTLE_TASK_DELAY_MS));
    }
}
