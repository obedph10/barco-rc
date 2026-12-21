#pragma once

#include <stdbool.h>
#include <stdint.h>

#define BRC_PROTOCOL_MAGIC 0x42524331u /* "BRC1" */
#define BRC_PROTOCOL_VERSION 1u
#define BRC_COMMAND_PERIOD_MS 20u
#define BRC_COMMAND_TIMEOUT_MS 120u
#define BRC_NEUTRAL_HOLD_MS 1000u

enum brc_command_flags {
    BRC_FLAG_GAMEPAD_OK = 1u << 0,
    BRC_FLAG_ENABLE_HELD = 1u << 1,
    BRC_FLAG_ARM_EDGE = 1u << 2,
    BRC_FLAG_ESTOP = 1u << 3,
};

typedef struct {
    uint32_t magic;
    uint8_t version;
    uint8_t flags;
    uint16_t reserved;
    uint32_t sequence;
    uint32_t sender_ms;
    int16_t throttle; /* -1000..1000; Revision A uses 0..1000 forward only */
    int16_t steering; /* -1000..1000 */
    uint32_t crc32;
} brc_command_t;

typedef enum {
    BRC_DISARMED = 0,
    BRC_ARMED = 1,
    BRC_FAULT = 2,
} brc_state_t;

typedef struct {
    brc_state_t state;
    uint32_t last_valid_ms;
    uint32_t last_sequence;
    uint32_t neutral_since_ms;
    bool have_frame;
    bool last_enable;
} brc_failsafe_t;

typedef struct {
    int16_t throttle;
    int16_t steering;
    bool armed;
} brc_output_t;

uint32_t brc_crc32(const void *data, uint32_t length);
void brc_command_finalize(brc_command_t *command);
bool brc_command_valid(const brc_command_t *command);
void brc_failsafe_init(brc_failsafe_t *failsafe, uint32_t now_ms);
brc_output_t brc_failsafe_step(brc_failsafe_t *failsafe,
                               const brc_command_t *command,
                               bool frame_received,
                               uint32_t now_ms,
                               bool local_power_good);
