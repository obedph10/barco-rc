#include "protocol.h"

#include <stddef.h>

static int16_t clamp_axis(int16_t value) {
    if (value > 1000) return 1000;
    if (value < -1000) return -1000;
    return value;
}

uint32_t brc_crc32(const void *data, uint32_t length) {
    const uint8_t *p = (const uint8_t *)data;
    uint32_t crc = 0xffffffffu;
    for (uint32_t i = 0; i < length; ++i) {
        crc ^= p[i];
        for (uint8_t bit = 0; bit < 8; ++bit)
            crc = (crc >> 1) ^ (0xedb88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}

void brc_command_finalize(brc_command_t *command) {
    command->magic = BRC_PROTOCOL_MAGIC;
    command->version = BRC_PROTOCOL_VERSION;
    command->reserved = 0;
    command->throttle = clamp_axis(command->throttle);
    command->steering = clamp_axis(command->steering);
    command->crc32 = 0;
    command->crc32 = brc_crc32(command, (uint32_t)offsetof(brc_command_t, crc32));
}

bool brc_command_valid(const brc_command_t *command) {
    if (command == NULL || command->magic != BRC_PROTOCOL_MAGIC ||
        command->version != BRC_PROTOCOL_VERSION || command->reserved != 0)
        return false;
    if (command->throttle < -1000 || command->throttle > 1000 ||
        command->steering < -1000 || command->steering > 1000)
        return false;
    return command->crc32 ==
           brc_crc32(command, (uint32_t)offsetof(brc_command_t, crc32));
}

void brc_failsafe_init(brc_failsafe_t *f, uint32_t now_ms) {
    f->state = BRC_DISARMED;
    f->last_valid_ms = now_ms;
    f->last_sequence = 0;
    f->neutral_since_ms = now_ms;
    f->have_frame = false;
    f->last_enable = false;
}

brc_output_t brc_failsafe_step(brc_failsafe_t *f, const brc_command_t *c,
                               bool received, uint32_t now_ms,
                               bool local_power_good) {
    brc_output_t out = {0, 0, false};
    bool fresh = false;
    if (received && brc_command_valid(c) &&
        (!f->have_frame || c->sequence != f->last_sequence)) {
        fresh = true;
        f->have_frame = true;
        f->last_sequence = c->sequence;
        f->last_valid_ms = now_ms;
    }

    if (!local_power_good || !f->have_frame ||
        (uint32_t)(now_ms - f->last_valid_ms) > BRC_COMMAND_TIMEOUT_MS) {
        f->state = BRC_FAULT;
        f->last_enable = false;
        f->neutral_since_ms = now_ms;
        return out;
    }
    if (!fresh) return out; /* never prolong an old command */

    const bool gamepad_ok = (c->flags & BRC_FLAG_GAMEPAD_OK) != 0;
    const bool enable = (c->flags & BRC_FLAG_ENABLE_HELD) != 0;
    const bool estop = (c->flags & BRC_FLAG_ESTOP) != 0;
    const bool neutral = c->throttle >= -30 && c->throttle <= 30 &&
                         c->steering >= -50 && c->steering <= 50;
    if (!gamepad_ok || estop || !enable) {
        f->state = estop || !gamepad_ok ? BRC_FAULT : BRC_DISARMED;
        f->last_enable = enable;
        f->neutral_since_ms = now_ms;
        return out;
    }
    if (!neutral) f->neutral_since_ms = now_ms;

    const bool manual_arm = (c->flags & BRC_FLAG_ARM_EDGE) != 0;
    if (f->state != BRC_ARMED) {
        if (manual_arm && neutral &&
            (uint32_t)(now_ms - f->neutral_since_ms) >= BRC_NEUTRAL_HOLD_MS)
            f->state = BRC_ARMED;
        else
            return out;
    }
    f->last_enable = enable;
    out.armed = true;
    out.throttle = c->throttle < 0 ? 0 : c->throttle;
    out.steering = c->steering;
    return out;
}
