#include "led.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <esp_log.h>
#include <driver/rmt_tx.h>

static const char *TAG = "TaskLed";

// Global queue handle
QueueHandle_t led_queue = NULL;

// RMT channel handle
static rmt_channel_handle_t led_channel = NULL;
static rmt_encoder_handle_t led_encoder = NULL;

// WS2812 timing (in nanoseconds for 10MHz resolution = 100ns per tick)
#define WS2812_T0H_NS  (350)   // 0 bit high time: 350ns (3.5 ticks)
#define WS2812_T0L_NS  (900)   // 0 bit low time: 900ns (9 ticks)
#define WS2812_T1H_NS  (900)   // 1 bit high time: 900ns (9 ticks)
#define WS2812_T1L_NS  (350)   // 1 bit low time: 350ns (3.5 ticks)
#define WS2812_RESET_US (280)  // Reset time: >280us

// Custom encoder context
typedef struct {
    rmt_encoder_t base;
    rmt_encoder_t *bytes_encoder;
    rmt_encoder_t *copy_encoder;
    int state;
    rmt_symbol_word_t reset_code;
} rmt_led_strip_encoder_t;

static size_t rmt_encode_led_strip(rmt_encoder_t *encoder, rmt_channel_handle_t channel,
                                     const void *primary_data, size_t data_size, rmt_encode_state_t *ret_state) {
    rmt_led_strip_encoder_t *led_encoder = __containerof(encoder, rmt_led_strip_encoder_t, base);
    rmt_encode_state_t session_state = RMT_ENCODING_RESET;
    rmt_encode_state_t state = RMT_ENCODING_RESET;
    size_t encoded_symbols = 0;
    
    switch (led_encoder->state) {
    case 0: // send RGB data
        encoded_symbols += led_encoder->bytes_encoder->encode(led_encoder->bytes_encoder, channel, primary_data, data_size, &session_state);
        if (session_state & RMT_ENCODING_COMPLETE) {
            led_encoder->state = 1; // switch to next state when current encoding session finished
        }
        if (session_state & RMT_ENCODING_MEM_FULL) {
            state |= RMT_ENCODING_MEM_FULL;
            goto out; // yield if there's no free space to put other encoding artifacts
        }
    // fall-through
    case 1: // send reset code
        encoded_symbols += led_encoder->copy_encoder->encode(led_encoder->copy_encoder, channel, &led_encoder->reset_code,
                                                             sizeof(led_encoder->reset_code), &session_state);
        if (session_state & RMT_ENCODING_COMPLETE) {
            led_encoder->state = RMT_ENCODING_RESET; // back to the initial encoding session
            state |= RMT_ENCODING_COMPLETE;
        }
        if (session_state & RMT_ENCODING_MEM_FULL) {
            state |= RMT_ENCODING_MEM_FULL;
            goto out;
        }
    }
out:
    *ret_state = state;
    return encoded_symbols;
}

static esp_err_t rmt_del_led_strip_encoder(rmt_encoder_t *encoder) {
    rmt_led_strip_encoder_t *led_encoder = __containerof(encoder, rmt_led_strip_encoder_t, base);
    rmt_del_encoder(led_encoder->bytes_encoder);
    rmt_del_encoder(led_encoder->copy_encoder);
    free(led_encoder);
    return ESP_OK;
}

static esp_err_t rmt_led_strip_encoder_reset(rmt_encoder_t *encoder) {
    rmt_led_strip_encoder_t *led_encoder = __containerof(encoder, rmt_led_strip_encoder_t, base);
    rmt_encoder_reset(led_encoder->bytes_encoder);
    rmt_encoder_reset(led_encoder->copy_encoder);
    led_encoder->state = RMT_ENCODING_RESET;
    return ESP_OK;
}

static esp_err_t rmt_new_led_strip_encoder(rmt_encoder_handle_t *ret_encoder) {
    esp_err_t ret = ESP_OK;
    rmt_led_strip_encoder_t *led_encoder = calloc(1, sizeof(rmt_led_strip_encoder_t));
    led_encoder->base.encode = rmt_encode_led_strip;
    led_encoder->base.del = rmt_del_led_strip_encoder;
    led_encoder->base.reset = rmt_led_strip_encoder_reset;
    
    // GRB format for WS2812
    rmt_bytes_encoder_config_t bytes_encoder_config = {
        .bit0 = {
            .level0 = 1,
            .duration0 = WS2812_T0H_NS / 100, // 100ns resolution
            .level1 = 0,
            .duration1 = WS2812_T0L_NS / 100,
        },
        .bit1 = {
            .level0 = 1,
            .duration0 = WS2812_T1H_NS / 100,
            .level1 = 0,
            .duration1 = WS2812_T1L_NS / 100,
        },
        .flags.msb_first = 1,
    };
    ret = rmt_new_bytes_encoder(&bytes_encoder_config, &led_encoder->bytes_encoder);
    
    rmt_copy_encoder_config_t copy_encoder_config = {};
    ret = rmt_new_copy_encoder(&copy_encoder_config, &led_encoder->copy_encoder);
    
    uint32_t reset_ticks = WS2812_RESET_US * 10; // 10MHz clock
    led_encoder->reset_code = (rmt_symbol_word_t) {
        .level0 = 0,
        .duration0 = reset_ticks & 0x7FFF,
        .level1 = 0,
        .duration1 = (reset_ticks >> 15) & 0x7FFF,
    };
    
    *ret_encoder = &led_encoder->base;
    return ret;
}

void led_init(void) {
    // RMT TX channel configuration
    rmt_tx_channel_config_t tx_config = {
        .gpio_num = LED_GPIO_PIN,
        .clk_src = RMT_CLK_SRC_DEFAULT,
        .resolution_hz = 10 * 1000 * 1000, // 10MHz, 100ns per tick
        .mem_block_symbols = 64,
        .trans_queue_depth = 4,
    };
    ESP_ERROR_CHECK(rmt_new_tx_channel(&tx_config, &led_channel));
    
    // Create LED strip encoder
    ESP_ERROR_CHECK(rmt_new_led_strip_encoder(&led_encoder));
    
    // Enable RMT channel
    ESP_ERROR_CHECK(rmt_enable(led_channel));
    
    // Create message queue
    led_queue = xQueueCreate(10, sizeof(led_message_t));
    if (led_queue == NULL) {
        ESP_LOGE(TAG, "Failed to create LED queue");
        return;
    }

    // Turn off LED initially
    uint8_t pixels[3] = {0, 0, 0}; // GRB format
    rmt_transmit_config_t tx_cfg = {
        .loop_count = 0,
    };
    rmt_transmit(led_channel, led_encoder, pixels, sizeof(pixels), &tx_cfg);
    
    ESP_LOGI(TAG, "LED initialized on GPIO %d", LED_GPIO_PIN);
}

void led_set_color(led_color_t color) {
    // WS2812 uses GRB format
    uint8_t pixels[3];
    pixels[0] = color.green;
    pixels[1] = color.red;
    pixels[2] = color.blue;
    
    rmt_transmit_config_t tx_cfg = {
        .loop_count = 0,
    };
    
    ESP_ERROR_CHECK(rmt_transmit(led_channel, led_encoder, pixels, sizeof(pixels), &tx_cfg));
    rmt_tx_wait_all_done(led_channel, portMAX_DELAY);
}

void led_send_command(led_command_type_t cmd, led_color_t color, uint16_t duration_ms) {
    if (led_queue == NULL) {
        ESP_LOGE(TAG, "LED queue not initialized");
        return;
    }

    led_message_t message = {
        .command = cmd,
        .color = color,
        .duration_ms = duration_ms
    };

    if (xQueueSend(led_queue, &message, pdMS_TO_TICKS(100)) != pdTRUE) {
        ESP_LOGW(TAG, "Failed to send LED command - queue full");
    }
}

void TaskLed(void *pvParameters) {
    ESP_LOGI(TAG, "Starting LED task");
    
    // Initialize LED system
    led_init();

    // Start with a green color to indicate system ready
    led_color_t startup_color = LED_COLOR_GREEN;
    led_set_color(startup_color);
    
    led_message_t received_message;
    led_color_t current_color = startup_color;
    
    while (1) {
        // Wait for LED commands from queue
        if (xQueueReceive(led_queue, &received_message, pdMS_TO_TICKS(LED_TASK_DELAY_MS)) == pdTRUE) {
            ESP_LOGI(TAG, "Received command: %d, Color: R=%d G=%d B=%d", 
                     received_message.command, 
                     received_message.color.red,
                     received_message.color.green,
                     received_message.color.blue);

            switch (received_message.command) {
                case LED_CMD_SET_COLOR:
                    current_color = received_message.color;
                    led_set_color(current_color);
                    break;

                case LED_CMD_BLINK:
                    // Blink pattern
                    for (int i = 0; i < 3; i++) {
                        led_set_color(received_message.color);
                        vTaskDelay(pdMS_TO_TICKS(received_message.duration_ms));
                        led_color_t off = LED_COLOR_OFF;
                        led_set_color(off);
                        vTaskDelay(pdMS_TO_TICKS(received_message.duration_ms));
                    }
                    // Restore previous color
                    led_set_color(current_color);
                    break;

                case LED_CMD_PULSE:
                    // Pulse effect (fade in/out)
                    for (int brightness = 0; brightness <= 255; brightness += 5) {
                        led_color_t pulse_color = {
                            (received_message.color.red * brightness) / 255,
                            (received_message.color.green * brightness) / 255,
                            (received_message.color.blue * brightness) / 255
                        };
                        led_set_color(pulse_color);
                        vTaskDelay(pdMS_TO_TICKS(10));
                    }
                    for (int brightness = 255; brightness >= 0; brightness -= 5) {
                        led_color_t pulse_color = {
                            (received_message.color.red * brightness) / 255,
                            (received_message.color.green * brightness) / 255,
                            (received_message.color.blue * brightness) / 255
                        };
                        led_set_color(pulse_color);
                        vTaskDelay(pdMS_TO_TICKS(10));
                    }
                    // Restore previous color
                    led_set_color(current_color);
                    break;

                case LED_CMD_OFF:
                    current_color = (led_color_t)LED_COLOR_OFF;
                    led_set_color(current_color);
                    break;

                default:
                    ESP_LOGW(TAG, "Unknown LED command: %d", received_message.command);
                    break;
            }
        }
        
        // Task delay to prevent CPU hogging
        vTaskDelay(pdMS_TO_TICKS(LED_TASK_DELAY_MS));
    }
}