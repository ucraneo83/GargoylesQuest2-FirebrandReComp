/* Stands in for the C code generated from the ROM, so that the program we hand out holds none of it: the whole game
 * runs on nesrecomp's cycle interpreter. Based on nesrecomp's runner/cyc/cyc_native_none.c (PolyForm Noncommercial
 * 1.0.0). Added here: the game's name and the check numbers of the one supported ROM, so that any other is refused. */
#include "cyc_recomp.h"

#include <stddef.h>

const char    *cyc_native_display_name = "Gargoyle's Quest II ReComp";
const char    *cyc_native_program_name = "Gargoyle's Quest II (USA)";
const uint32_t cyc_native_prg_hash = 0x95AD2CE9u;
const uint32_t cyc_native_cart_hash = 0x2A1D70E0u;
const uint32_t cyc_native_fds_bios_crc32 = 0;
const uint16_t cyc_native_observed_reads[1] = { 0 };
const unsigned cyc_native_observed_read_count = 0;
const char    *cyc_native_fds_bios_path = NULL;
const char    *cyc_native_fds_image_path = NULL;
const char    *cyc_native_fds_hle = NULL;
const uint8_t  cyc_native_console = 0;          /* the board's default */
const CycRamView *const cyc_native_ram_views[1] = { NULL };
const uint32_t cyc_native_ram_view_count = 0;
const CycHookSite cyc_native_hook_sites[1] = { { NULL, 0, 0, 0 } };
const uint32_t cyc_native_hook_site_count = 0;

bool cyc_native_has(uint16_t addr) {
    (void)addr;
    return false;
}
#if NESRECOMP_NATIVE_PRG_GUARDS
bool cyc_native_prg_guard_available(void) { return false; }
#endif

void cyc_native_run(void) {
}
bool cyc_native_prg_code_byte(uint32_t offset) {
    (void)offset;
    return false;
}
