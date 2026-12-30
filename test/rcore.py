"""The recompiled game's own machine (test/core, library build-core/libgq2core.so) with the same calls as qnes.QNes, so
that a route found here replays exactly in the recomp. Use it everywhere with GQ2_CORE=recomp (see pw.new_game)."""
import ctypes as C, os, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = dict(a=0x80, b=0x40, select=0x20, start=0x10, up=8, down=4, left=2, right=1)

class RNes:
    bpp = 4
    def __init__(s, rom, ones=False):
        L = s.L = C.CDLL(os.path.join(HERE, '../build-core/libgq2core.so')); s.joy = 0; s.n = 0
        L.gq2_start.argtypes = [C.c_char_p, C.c_size_t, C.c_int]; L.gq2_ram.restype = C.POINTER(C.c_uint8 * 2048)
        L.gq2_picture.restype = C.POINTER(C.c_uint32 * 61440)
        L.gq2_save.argtypes, L.gq2_save.restype = [C.POINTER(C.POINTER(C.c_uint8))], C.c_size_t
        L.gq2_load.argtypes = [C.c_char_p, C.c_size_t]; L.gq2_free.argtypes = [C.c_void_p]
        data = open(rom, 'rb').read()
        if not L.gq2_start(data, len(data), int(ones)): raise RuntimeError('the core does not take this ROM')
    @property
    def ram(s): return s.L.gq2_ram().contents
    def r(s, a): return s.ram[a]
    def r16(s, a): return s.r(a) | s.r(a + 1) << 8
    def w(s, a, v): s.L.gq2_poke(a, v)
    def hold(s, keys=''): s.joy = sum(KEYS[k] for k in keys.split('+') if k)
    def step(s, n=1, god=0, stop=-1):
        d = s.L.gq2_step(n, s.joy, god, stop); s.n += d; return d
    wait = step
    def press(s, key, hold=3, after=3): s.hold(key); s.step(hold); s.hold(); s.step(after)
    def save(s):
        p = C.POINTER(C.c_uint8)(); n = s.L.gq2_save(C.byref(p))
        if not n: raise RuntimeError('state not saved')
        b = C.string_at(p, n); s.L.gq2_free(p); return zlib.compress(b, 1)
    def load(s, b):
        b = zlib.decompress(b)
        if not s.L.gq2_load(b, len(b)): raise RuntimeError('state not loaded')
    def rows(s): return np.frombuffer(s.L.gq2_picture().contents, '<u4').reshape(240, 256) & 0xFFFFFF
    def shot(s, path):
        from PIL import Image
        v = s.rows(); Image.fromarray(np.dstack([v >> 16 & 255, v >> 8 & 255, v & 255]).astype('uint8')).save(path)
