"""Reduced flashing over the whole recorded journey, off against on:  flash.py INPUT LAST_FRAME [OUT_PREFIX]
Plays INPUT on QuickNES (God mode rule 1) and sends every picture through the code of src/gq2_extras.c (FlashFlicker_Apply,
step 12). A flash = two opposite changes of the mean brightness of the whole picture of 10 % (25 of 255) or more, as WCAG
2.3.1 counts; more than three within a second is too many. Also counts how many pictures of ordinary play are touched."""
import sys, os, ctypes, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); so = root + '/test/cov/flash.so'
src = '''#include "flash_flicker.h"
static RecompFlashGuard *g; static FlashFlicker f;
int go(uint8_t *p, int w, int h) { if (!g) g = recomp_flash_guard_create(); return FlashFlicker_Apply(&f, g, kRecompFlashGuardStandard, p, w, h, w * 4); }'''
subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-I', root + '/src', '-I', root + '/recomp-ui/src', '-o', so, '-x', 'c', '-', root + '/recomp-ui/src/common/recomp_flash_guard.c'], input=src.encode(), check=True)
L = ctypes.CDLL(so); g = new_game(); g.step(0); S = [l.split(None, 1) for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; i = 0; last = int(sys.argv[2])
A = np.zeros(last, np.float32); B = np.zeros(last, np.float32); T = np.zeros(last, bool); lum = lambda a: float((a >> 16 & 255).mean() * .2126 + (a >> 8 & 255).mean() * .7152 + (a & 255).mean() * .0722)
for n in range(last):
    while i < len(S) and int(S[i][0]) <= n: k = S[i][1].strip().lower(); g.hold('' if k == '-' else k); i += 1
    if g.r(0x38) and 1 <= g.r(0x36) <= 8: g.w(0x38, g.r(0x36))
    g.step(); v = g.rows().astype(np.uint32); p = np.ascontiguousarray(v if g.bpp == 4 else (v >> 11) * 255 // 31 << 16 | (v >> 5 & 63) * 255 // 63 << 8 | (v & 31) * 255 // 31).astype(np.uint32); A[n] = lum(p[::2, ::2])
    T[n] = L.go(p.ctypes.data_as(ctypes.c_void_p), p.shape[1], p.shape[0]); B[n] = lum(p[::2, ::2]) if T[n] else A[n]
def turns(v):
    lo = hi = v[0]; d = 0; out = []
    for n, x in enumerate(v):
        hi = max(hi, x); lo = min(lo, x)
        if d >= 0 and x <= hi - 25.5:
            if d: out.append(n)
            d = -1; lo = x
        elif d <= 0 and x >= lo + 25.5:
            if d: out.append(n)
            d = 1; hi = x
    return out
def worst(t):    # flashes (pairs of turns) in the worst second
    b = (0, 0)
    for j, n in enumerate(t): b = max(b, (sum(1 for x in t[j:j + 40] if x < n + 60) / 2, n))
    return b
for tag, v in (('off', A), ('on', B)):
    t = turns(v); print('%-3s: %d big turns, worst second %.1f flashes at frame %d' % ((tag, len(t)) + worst(t)))
    if tag == 'off': bad = sorted({n // 60 for j, n in enumerate(t) if sum(1 for x in t[j:j + 40] if x < n + 60) > 6}); print('seconds with more than three flashes:', len(bad), bad[:40])
print('pictures touched: %d of %d (%.2f %%)' % (T.sum(), last, 100 * T.mean()))
np.savez_compressed(root + '/test/cov/flash.npz', A=A, B=B, T=T)
