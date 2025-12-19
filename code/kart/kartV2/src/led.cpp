#include "led.h"
#include <driver/rmt_tx.h>
#include <esp_err.h>
#include <esp_log.h>
#include <freertos/FreeRTOS.h>
#include <freertos/queue.h>
#include <freertos/task.h>
#include <stdlib.h>

static const char *TAG = "TaskLed";

// Global queue handle (kept for compatibility)
QueueHandle_t led_queue = NULL;

// RMT channel and encoder handles
static rmt_channel_handle_t led_channel = NULL;
static rmt_encoder_handle_t led_encoder = NULL;

// Track last requested color so ON/TOGGLE know what to restore
static uint8_t current_r = 255;
static uint8_t current_g = 255;
static uint8_t current_b = 255;
static bool led_initialized = false;

// WS2812 timing (nanoseconds at 10MHz resolution = 100ns per tick)
#define WS2812_T0H_NS  (350)
#define WS2812_T0L_NS  (900)
#define WS2812_T1H_NS  (900)
#define WS2812_T1L_NS  (350)
#define WS2812_RESET_US (280)

// Minimal LED strip encoder copied from kart v1 (proven working)
typedef struct {
    rmt_encoder_t base;
    rmt_encoder_t *bytes_encoder;
    rmt_encoder_t *copy_encoder;
    int state;
    rmt_symbol_word_t reset_code;
} rmt_led_strip_encoder_t;

static size_t rmt_encode_led_strip(rmt_encoder_t *encoder, rmt_channel_handle_t channel,
                                   const void *primary_data, size_t data_size, rmt_encode_state_t *ret_state) {
    rmt_led_strip_encoder_t *led_encoder_ctx = __containerof(encoder, rmt_led_strip_encoder_t, base);
    rmt_encode_state_t session_state = RMT_ENCODING_RESET;
    rmt_encode_state_t state = RMT_ENCODING_RESET;
    size_t encoded_symbols = 0;

    switch (led_encoder_ctx->state) {
    case 0: // send RGB data
        encoded_symbols += led_encoder_ctx->bytes_encoder->encode(led_encoder_ctx->bytes_encoder, channel, primary_data, data_size, &session_state);
        if (session_state & RMT_ENCODING_COMPLETE) {
            led_encoder_ctx->state = 1; // move to reset pulse
        }
        if (session_state & RMT_ENCODING_MEM_FULL) {
            state = static_cast<rmt_encode_state_t>(state | RMT_ENCODING_MEM_FULL);
            goto out;
        }
        // fall-through
    case 1: // send reset code
        encoded_symbols += led_encoder_ctx->copy_encoder->encode(led_encoder_ctx->copy_encoder, channel,
                                                                 &led_encoder_ctx->reset_code, sizeof(led_encoder_ctx->reset_code), &session_state);
        if (session_state & RMT_ENCODING_COMPLETE) {
            led_encoder_ctx->state = RMT_ENCODING_RESET;
            state = static_cast<rmt_encode_state_t>(state | RMT_ENCODING_COMPLETE);
        }
        if (session_state & RMT_ENCODING_MEM_FULL) {
            state = static_cast<rmt_encode_state_t>(state | RMT_ENCODING_MEM_FULL);
            goto out;
        }
    }
out:
    *ret_state = state;
    return encoded_symbols;
}

static esp_err_t rmt_del_led_strip_encoder(rmt_encoder_t *encoder) {
    rmt_led_strip_encoder_t *led_encoder_ctx = __containerof(encoder, rmt_led_strip_encoder_t, base);
    rmt_del_encoder(led_encoder_ctx->bytes_encoder);
    rmt_del_encoder(led_encoder_ctx->copy_encoder);
    free(led_encoder_ctx);
    return ESP_OK;
}

static esp_err_t rmt_led_strip_encoder_reset(rmt_encoder_t *encoder) {
    rmt_led_strip_encoder_t *led_encoder_ctx = __containerof(encoder, rmt_led_strip_encoder_t, base);
    rmt_encoder_reset(led_encoder_ctx->bytes_encoder);
    rmt_encoder_reset(led_encoder_ctx->copy_encoder);
    led_encoder_ctx->state = RMT_ENCODING_RESET;
    return ESP_OK;
}

static esp_err_t rmt_new_led_strip_encoder(rmt_encoder_handle_t *ret_encoder) {
    rmt_led_strip_encoder_t *led_encoder_ctx = (rmt_led_strip_encoder_t *)calloc(1, sizeof(rmt_led_strip_encoder_t));
    if (!led_encoder_ctx) {
        return ESP_ERR_NO_MEM;
    }

    led_encoder_ctx->base.encode = rmt_encode_led_strip;
    led_encoder_ctx->base.del = rmt_del_led_strip_encoder;
    led_encoder_ctx->base.reset = rmt_led_strip_encoder_reset;

    // GRB order for WS2812
    rmt_bytes_encoder_config_t bytes_encoder_config = {
        .bit0 = {
            .duration0 = WS2812_T0H_NS / 100,
            .level0 = 1,
            .duration1 = WS2812_T0L_NS / 100,
            .level1 = 0,
        },
        .bit1 = {
            .duration0 = WS2812_T1H_NS / 100,
            .level0 = 1,
            .duration1 = WS2812_T1L_NS / 100,
            .level1 = 0,
        },
        .flags = {
            .msb_first = 1,
        },
    };
    ESP_ERROR_CHECK(rmt_new_bytes_encoder(&bytes_encoder_config, &led_encoder_ctx->bytes_encoder));

    rmt_copy_encoder_config_t copy_encoder_config = {};
    ESP_ERROR_CHECK(rmt_new_copy_encoder(&copy_encoder_config, &led_encoder_ctx->copy_encoder));

    uint32_t reset_ticks = WS2812_RESET_US * 10; // 10MHz clock
    led_encoder_ctx->reset_code = (rmt_symbol_word_t){
        .duration0 = static_cast<uint16_t>(reset_ticks & 0x7FFF),
        .level0 = 0,
        .duration1 = static_cast<uint16_t>((reset_ticks >> 15) & 0x7FFF),
        .level1 = 0,
    };

    *ret_encoder = &led_encoder_ctx->base;
    return ESP_OK;
}

static void led_write_rgb(uint8_t r, uint8_t g, uint8_t b) {
    // WS2812 expects GRB order
    uint8_t pixels[3] = {g, r, b};
    rmt_transmit_config_t tx_cfg = {.loop_count = 0};
    ESP_ERROR_CHECK(rmt_transmit(led_channel, led_encoder, pixels, sizeof(pixels), &tx_cfg));
    ESP_ERROR_CHECK(rmt_tx_wait_all_done(led_channel, portMAX_DELAY));
}

void led_init(void) {
    // RMT TX channel configuration (matches kart v1 that was working)
    rmt_tx_channel_config_t tx_config = {
        .gpio_num = LED_GPIO_PIN,
        .clk_src = RMT_CLK_SRC_DEFAULT,
        .resolution_hz = 10 * 1000 * 1000, // 10MHz, 100ns per tick
        .mem_block_symbols = 64,
        .trans_queue_depth = 4,
    };
    ESP_ERROR_CHECK(rmt_new_tx_channel(&tx_config, &led_channel));

    ESP_ERROR_CHECK(rmt_new_led_strip_encoder(&led_encoder));
    ESP_ERROR_CHECK(rmt_enable(led_channel));

    // Keep queue for compatibility even if unused now
    led_queue = xQueueCreate(4, sizeof(led_message_t));

    // Clear LED
    led_write_rgb(0, 0, 0);
    led_initialized = true;
    ESP_LOGI(TAG, "LED initialized on GPIO%d via RMT", LED_GPIO_PIN);
}

void led_send_command(led_command_type_t cmd, uint16_t duration_ms) {
    if (!led_initialized) {
        ESP_LOGW(TAG, "LED command ignored: RMT not initialized yet");
        return;
    }

    switch (cmd) {
        case LED_CMD_ON:
            led_set_color(current_r, current_g, current_b);
            break;
        case LED_CMD_OFF:
            led_set_color(0, 0, 0);
            break;
        case LED_CMD_TOGGLE: {
            bool is_on = (current_r > 0 || current_g > 0 || current_b > 0);
            if (is_on) {
                led_set_color(0, 0, 0);
            } else {
                led_set_color(255, 255, 255);
            }
            break;
        }
        case LED_CMD_BLINK:
            led_set_color(255, 255, 255);
            vTaskDelay(pdMS_TO_TICKS(duration_ms));
            led_set_color(0, 0, 0);
            break;
        case LED_CMD_SET_COLOR:
        default:
            // SET_COLOR is handled by led_set_color directly
            break;
    }
}

void led_set_color(uint8_t r, uint8_t g, uint8_t b) {
    if (!led_initialized) {
        ESP_LOGW(TAG, "LED set ignored: RMT not initialized yet");
        return;
    }

    current_r = r;
    current_g = g;
    current_b = b;
    led_write_rgb(r, g, b);
}

void TaskLed(void *pvParameters) {
    ESP_LOGI(TAG, "Starting LED task (RMT/WS2812)");

    led_init();
    // Show a quick white pulse so we know the LED works
    led_set_color(64, 64, 64);

    while (1) {
        vTaskDelay(pdMS_TO_TICKS(LED_TASK_DELAY_MS));
    }
}
