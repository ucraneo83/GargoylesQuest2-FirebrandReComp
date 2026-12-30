/*
 * gq2_extras.c - what this project adds to the cycle host (cyc_host_extras.h).
 *
 * Testing mode > God mode, off by default. When off, nothing here reads or
 * writes the machine.
 *
 * The game's own bytes (found and checked with test/godmode.py):
 *   $36 maximum life   $38 life   $30 Firebrand's state (6 = dying)
 *   $0204 height of his first sprite
 * Rule 1: before every frame, life = maximum life.
 * Rule 2: an instant death writes life 0 and state 6 without a damage step, so
 *   rule 1 cannot stop it. When that is seen, the machine goes back to the
 *   last moment he stood still; if he dies again within two seconds, to an
 *   older one.
 *
 * Accessibility > Reduced flashing, off by default. Works on the finished picture
 * only (recomp-ui's flash guard with flash_flicker.h of Quintet Enhanced Recomp in
 * front); the machine never sees it. While off, the present hook is NULL and the
 * engine shows its own picture as if this file were not there.
 */
#include "cyc_host_extras.h"
#include "cyc_mod.h"
#include "cyc_render.h"
#include "cyc_state.h"
#include <stdlib.h>
#include <string.h>
#include "flash_flicker.h"

enum { LIFE_MAX = 0x36, LIFE = 0x38, LIVES = 0x39, STATE = 0x30, SPRITE_Y = 0x204, DYING = 6 };
enum { PLACES = 8, STILL_FRAMES = 20, AGAIN_FRAMES = 120 };

static bool s_on, s_log;
static CycSnapshot *s_place[PLACES];   /* oldest first */
static int s_places, s_still;
static long s_frame, s_last_back = -AGAIN_FRAMES;
static uint8_t s_seen_state, s_seen_y;

static void forget_places(void)
{
    s_places = s_still = 0;
    s_last_back = s_frame - AGAIN_FRAMES;
}

static void remember_place(void)
{
    CycSnapshot *slot;
    if (s_places < PLACES) {
        if (!s_place[s_places] && !(s_place[s_places] = cyc_snapshot_new())) return;
        slot = s_place[s_places++];
    } else {                            /* reuse the oldest */
        slot = s_place[0];
        memmove(s_place, s_place + 1, (PLACES - 1) * sizeof s_place[0]);
        s_place[PLACES - 1] = slot;
    }
    cyc_snapshot_take(slot);
}

/* --life-log: one line whenever maximum life, life, lives or a death changes. */
static void log_life(void)
{
    static int last = -1;
    const int now = cyc_mod_peek(LIFE_MAX) << 24 | cyc_mod_peek(LIFE) << 16 | cyc_mod_peek(LIVES) << 8
                  | (cyc_mod_peek(STATE) == DYING);
    if (now != last)
        fprintf(stderr, "life-log frame %ld max %d life %d lives %d dying %d places %d\n", s_frame,
                now >> 24, now >> 16 & 255, now >> 8 & 255, now & 1, s_places);
    last = now;
}

static void frame_begin(void *ctx)
{
    (void)ctx;
    s_frame++;
    if (s_log) log_life();
    if (!s_on) return;
    const uint8_t max = cyc_mod_peek(LIFE_MAX), life = cyc_mod_peek(LIFE), state = cyc_mod_peek(STATE);
    if (max < 1 || max > 8) return;     /* no game running yet */
    if (life == 0) {
        if (state == DYING && s_places) {
            if (s_frame - s_last_back < AGAIN_FRAMES && s_places > 1) s_places--;
            s_last_back = s_frame;
            s_still = 0;
            cyc_snapshot_restore(s_place[s_places - 1]);
        }
        return;
    }
    if (life != max) cyc_mod_poke(LIFE, max);
    const uint8_t y = cyc_mod_peek(SPRITE_Y);
    s_still = state == s_seen_state && y == s_seen_y ? s_still + 1 : 0;
    s_seen_state = state;
    s_seen_y = y;
    if (s_still == STILL_FRAMES) { remember_place(); s_still = 0; }
}

/* ---- reduced flashing ---- */
static RecompFlashGuard *s_guard;
static FlashFlicker s_flicker;
static uint32_t *s_shown;               /* the picture with less flashing */
static size_t s_shown_room;
static int s_shown_w, s_shown_h;        /* 0: none yet, the engine shows its own */

static void flash_forget(void)
{
    recomp_flash_guard_reset(s_guard);
    memset(&s_flicker, 0, sizeof s_flicker);
    s_shown_w = s_shown_h = 0;
}

/* Once per machine frame, shown or not, so that a flash is measured in game time. */
static void flash_frame_end(void *ctx)
{
    (void)ctx;
    int w = 0, h = 0;
    const uint32_t *pic = cyc_render_present(&w, &h);
    if (!pic || w < 1 || h < 1) { s_shown_w = 0; return; }
    const size_t n = (size_t)w * (size_t)h;
    if (n > s_shown_room) {
        uint32_t *more = realloc(s_shown, n * sizeof *more);
        if (!more) { s_shown_w = 0; return; }
        s_shown = more;
        s_shown_room = n;
    }
    memcpy(s_shown, pic, n * sizeof *pic);
    FlashFlicker_Apply(&s_flicker, s_guard, kRecompFlashGuardStandard, (uint8_t *)s_shown, w, h, (size_t)w * 4);
    s_shown_w = w;
    s_shown_h = h;
}

static const uint32_t *flash_present(void *ctx, int *w, int *h)
{
    (void)ctx;
    if (!s_shown_w) return NULL;        /* the engine's own picture */
    *w = s_shown_w;
    *h = s_shown_h;
    return s_shown;
}

static void set_flash(bool on);

static void set_on(bool on)
{
    if (on != s_on) forget_places();
    s_on = on;
}

static void machine_changed(void *ctx) { (void)ctx; forget_places(); flash_forget(); }

static void load_setting(void *ctx, const char *key, const char *value)
{
    (void)ctx;
    if (!strcmp(key, "GodMode")) set_on(atoi(value) != 0);
    else if (!strcmp(key, "ReducedFlashing")) set_flash(atoi(value) != 0);
}

static bool flash_on(void);
static void save_settings(void *ctx, FILE *f)
{
    (void)ctx;
    fprintf(f, "GodMode = %d\nReducedFlashing = %d\n", s_on, flash_on());
}

static bool option(void *ctx, const char *name, const char *value)
{
    (void)ctx; (void)value;
    if (!strcmp(name, "--life-log")) { s_log = true; return true; }
    if (!strcmp(name, "--reduced-flashing")) { set_flash(true); return true; }
    if (strcmp(name, "--god-mode")) return false;
    set_on(true);
    return true;
}

static const CycHostOption OPTIONS[] = {
    { "--god-mode", false, "testing mode: no damage, no death" },
    { "--reduced-flashing", false, "soften whole-screen flashes" },
    { "--life-log", false, "print every change of life and lives" },
};

static CycHostExtras s_extras = {
    .load_setting = load_setting, .save_settings = save_settings,
    .power_on = machine_changed, .state_loaded = machine_changed, .frame_begin = frame_begin,
    .options = OPTIONS, .option_count = sizeof OPTIONS / sizeof OPTIONS[0], .option = option,
};

static bool flash_on(void) { return s_extras.present != NULL; }

static void set_flash(bool on)
{
    if (on && !s_guard && !(s_guard = recomp_flash_guard_create())) on = false;
    if (on == flash_on()) return;
    flash_forget();
    s_extras.frame_end = on ? flash_frame_end : NULL;
    s_extras.present = on ? flash_present : NULL;
}

#if __has_include("recomp_runtime_ui.h")
#include "recomp_runtime_ui.h"

static const RecompRuntimeUiItem ITEMS[] = {
    { .key = "gq2.reduced_flashing", .section = "Accessibility", .label = "Reduced flashing",
      .description = "Softens flashes of the whole screen. It lowers the risk for sensitive players; it is no guarantee.",
      .type = RECOMP_RUNTIME_UI_BOOL, .minimum = 0, .maximum = 1, .step = 1 },
    { .key = "gq2.god_mode", .section = "Testing mode", .label = "God mode",
      .description = "For quick test runs: no damage and no death. A fall puts you back where you last stood.",
      .type = RECOMP_RUNTIME_UI_BOOL, .minimum = 0, .maximum = 1, .step = 1 },
};

static int get_value(void *ctx, const RecompRuntimeUiItem *item, int *out)
{
    (void)ctx;
    if (!strcmp(item->key, "gq2.reduced_flashing")) { *out = flash_on(); return 1; }
    if (strcmp(item->key, "gq2.god_mode")) return 0;
    *out = s_on;
    return 1;
}

static int set_value(void *ctx, const RecompRuntimeUiItem *item, int value)
{
    (void)ctx;
    if (!strcmp(item->key, "gq2.reduced_flashing")) { set_flash(value != 0); return 1; }
    if (strcmp(item->key, "gq2.god_mode")) return 0;
    set_on(value != 0);
    return 1;
}

static const RecompRuntimeUiCallbacks CALLBACKS = { .get_value = get_value, .set_value = set_value };
#endif

const CycHostExtras *cyc_host_extras(void)
{
#if __has_include("recomp_runtime_ui.h")
    s_extras.menu_items = ITEMS;
    s_extras.menu_item_count = sizeof ITEMS / sizeof ITEMS[0];
    s_extras.menu_callbacks = &CALLBACKS;
#endif
    return &s_extras;
}
