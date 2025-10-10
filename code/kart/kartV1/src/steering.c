#include "steering.h"

static const char *TAG = "TaskSteering";

// Global queue handle
QueueHandle_t steering_queue = NULL;

void steering_init(void) {
    // Configure LEDC timer for servo PWM
    ledc_timer_config_t timer_config = {
        .duty_resolution = SERVO_PWM_RESOLUTION,
        .freq_hz = SERVO_PWM_FREQUENCY,
        .speed_mode = SERVO_PWM_MODE,
        .timer_num = SERVO_PWM_TIMER,
        .clk_cfg = LEDC_AUTO_CLK
    };
    ESP_ERROR_CHECK(ledc_timer_config(&timer_config));

    // Configure LEDC channel for servo
    ledc_channel_config_t channel_config = {
        .channel = SERVO_PWM_CHANNEL,
        .duty = 0,
        .gpio_num = STEERING_SERVO_PIN,
        .speed_mode = SERVO_PWM_MODE,
        .hpoint = 0,
        .timer_sel = SERVO_PWM_TIMER
    };
    ESP_ERROR_CHECK(ledc_channel_config(&channel_config));

    // Create message queue
    steering_queue = xQueueCreate(STEERING_QUEUE_SIZE, sizeof(steering_message_t));
    if (steering_queue == NULL) {
        ESP_LOGE(TAG, "Failed to create steering queue");
        return;
    }

    // Set initial position to center
    steering_set_angle(0);
    ESP_LOGI(TAG, "Steering system initialized - servo centered on GPIO %d", STEERING_SERVO_PIN);
}

void steering_set_angle(int16_t angle) {
    // Clamp angle to valid range
    if (angle > STEERING_MAX_ANGLE) {
        angle = STEERING_MAX_ANGLE;
        ESP_LOGW(TAG, "Angle clamped to maximum: %d", angle);
    } else if (angle < STEERING_MIN_ANGLE) {
        angle = STEERING_MIN_ANGLE;
        ESP_LOGW(TAG, "Angle clamped to minimum: %d", angle);
    }

    // Map angle (-10 to +10) to pulse width (500us to 2500us)
    // But scale it relative to the full 90 degree range of the servo
    // This keeps the servo movement small while using the full PWM range
    uint32_t pulse_width;
    
    // Scale the limited angle range to full servo range
    // angle (-10 to +10) mapped to pulse width with reduced travel
    float angle_scale = (float)angle / 90.0f;  // Normalize to -0.111 to +0.111 for ±10°
    
    if (angle >= 0) {
        // Right turn
        pulse_width = SERVO_CENTER_PULSE_WIDTH + 
                     (uint32_t)(angle_scale * (SERVO_MAX_PULSE_WIDTH - SERVO_CENTER_PULSE_WIDTH));
    } else {
        // Left turn  
        pulse_width = SERVO_CENTER_PULSE_WIDTH + 
                     (uint32_t)(angle_scale * (SERVO_CENTER_PULSE_WIDTH - SERVO_MIN_PULSE_WIDTH));
    }

    // Convert pulse width (microseconds) to duty cycle
    // For 50Hz (20ms period) with 14-bit resolution (16384 levels)
    // duty = (pulse_width / 20000) * 16384
    uint32_t duty_cycle = (pulse_width * ((1 << SERVO_PWM_RESOLUTION) - 1)) / 20000;

    // Set PWM duty cycle
    ESP_ERROR_CHECK(ledc_set_duty(SERVO_PWM_MODE, SERVO_PWM_CHANNEL, duty_cycle));
    ESP_ERROR_CHECK(ledc_update_duty(SERVO_PWM_MODE, SERVO_PWM_CHANNEL));

    ESP_LOGI(TAG, "Steering angle set to %d° (pulse: %luμs, duty: %lu)", 
             angle, pulse_width, duty_cycle);
}

void steering_send_command(int16_t angle) {
    if (steering_queue == NULL) {
        ESP_LOGE(TAG, "Steering queue not initialized");
        return;
    }

    steering_message_t message = {
        .angle = angle,
        .timestamp = xTaskGetTickCount()
    };

    if (xQueueSend(steering_queue, &message, pdMS_TO_TICKS(100)) != pdTRUE) {
        ESP_LOGW(TAG, "Failed to send steering command - queue full");
    } else {
        ESP_LOGI(TAG, "Steering command queued: %d degrees", angle);
    }
}

void TaskSteering(void *pvParameters) {
    ESP_LOGI(TAG, "Starting steering task");
    
    // Initialize steering system
    steering_init();

    steering_message_t received_message;
    
    while (1) {
        // Wait for steering commands from queue
        if (xQueueReceive(steering_queue, &received_message, pdMS_TO_TICKS(STEERING_TASK_DELAY_MS)) == pdTRUE) {
            // Process received steering command
            ESP_LOGI(TAG, "Processing steering command: %d° (timestamp: %lu)", 
                     received_message.angle, received_message.timestamp);
            
            steering_set_angle(received_message.angle);
        }
        
        // Task delay to prevent CPU hogging
        vTaskDelay(pdMS_TO_TICKS(STEERING_TASK_DELAY_MS));
    }
}
