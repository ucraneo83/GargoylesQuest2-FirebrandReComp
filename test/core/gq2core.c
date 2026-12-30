/* The recompiled game's own machine as a library for Python (test/core.py). Interpreter only: it holds no code
 * translated from the ROM. Starts the machine as cyc_host.c does, and runs a frame in the same order. */
#include "cyc_core.h"
#include "cyc_mod.h"
#include "cyc_run.h"
#include "cyc_state.h"
#include <stdlib.h>
#include <string.h>

int gq2_start(const uint8_t *rom, size_t size, int ones)
{
    cyc_run_native = false;
    cyc_ram_init = ones ? CYC_RAM_ONES : CYC_RAM_PATTERN;
    if (!cyc_load_ines(rom, size)) return 0;
    cyc_set_region(cyc_cart_region());
    cyc_power_on(0);
    cyc_run_power_on();
    return 1;
}

/* frames with the same buttons; hold_life: God mode's rule 1 before each. Only the last picture is drawn.
 * Stops early when $30 (Firebrand's state) becomes stop; returns the frames run. */
int gq2_step(int frames, int buttons, int hold_life, int stop)
{
    for (int i = 0; i < frames; i++) {
        const uint8_t *ram = cyc_cpu_ram();
        if (hold_life && ram[0x38] && ram[0x36] >= 1 && ram[0x36] <= 8 && ram[0x38] != ram[0x36]) cyc_mod_poke(0x38, ram[0x36]);
        cyc_set_controller(0, (uint8_t)buttons);
        cyc_picture_unobserved(CYC_PICTURE_UNOBSERVED_HOST, i < frames - 1);
        cyc_run_frame();
        if (stop >= 0 && cyc_cpu_ram()[0x30] == stop) return i + 1;
    }
    return frames;
}

const uint8_t *gq2_ram(void) { return cyc_cpu_ram(); }
int gq2_poke(int a, int v) { return cyc_mod_poke((uint16_t)a, (uint8_t)v); }
const uint32_t *gq2_picture(void) { return cyc_frame_argb(); }

/* returns the length; *out belongs to the caller (gq2_free) */
size_t gq2_save(uint8_t **out) { size_t n = 0; char e[200]; return cyc_state_save(out, &n, e, sizeof e) ? n : 0; }
int gq2_load(const uint8_t *p, size_t n) { char e[200]; return cyc_state_load(p, n, e, sizeof e); }
void gq2_free(void *p) { free(p); }
