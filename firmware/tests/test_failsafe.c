#include "../common/protocol.h"

#include <assert.h>
#include <stdio.h>

static brc_command_t frame(uint32_t seq, uint8_t flags, int16_t throttle) {
    brc_command_t c = {0};
    c.sequence = seq;
    c.flags = flags;
    c.throttle = throttle;
    brc_command_finalize(&c);
    return c;
}

int main(void) {
    brc_failsafe_t f;
    brc_failsafe_init(&f, 0);
    brc_command_t c = frame(1, BRC_FLAG_GAMEPAD_OK | BRC_FLAG_ENABLE_HELD, 0);
    assert(!brc_failsafe_step(&f, &c, true, 1000, true).armed);
    c = frame(2, BRC_FLAG_GAMEPAD_OK | BRC_FLAG_ENABLE_HELD | BRC_FLAG_ARM_EDGE, 0);
    assert(brc_failsafe_step(&f, &c, true, 2001, true).armed);
    c = frame(3, BRC_FLAG_GAMEPAD_OK | BRC_FLAG_ENABLE_HELD, 500);
    assert(brc_failsafe_step(&f, &c, true, 2021, true).throttle == 500);
    assert(!brc_failsafe_step(&f, &c, false, 2142, true).armed);
    c = frame(4, BRC_FLAG_GAMEPAD_OK | BRC_FLAG_ENABLE_HELD, 500);
    assert(!brc_failsafe_step(&f, &c, true, 2162, true).armed);
    c = frame(5, BRC_FLAG_GAMEPAD_OK | BRC_FLAG_ENABLE_HELD | BRC_FLAG_ESTOP, 500);
    assert(!brc_failsafe_step(&f, &c, true, 2182, true).armed);
    c = frame(6, BRC_FLAG_GAMEPAD_OK | BRC_FLAG_ENABLE_HELD, 0);
    c.crc32 ^= 1u;
    assert(!brc_failsafe_step(&f, &c, true, 2202, true).armed);
    puts("failsafe: OK");
    return 0;
}
