"""Top-down search for GQ2 on QuickNES save states: walks everywhere from a state and pictures each new screen.
Place = collision cells $2A-$2D + place on the screen ($32, $34).
  python3 test/walk.py START.st OUTDIR [max_steps]"""
import sys, os, hashlib
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game
from PIL import Image

def place(g): return bytes(g.ram[0x2A:0x2E]) + bytes((g.r(0x32) >> 3, g.r(0x34) >> 3))

def dark(g):
    v = g.rows() & 0x7FFF if g.bpp == 2 else g.rows() & 0xFFFFFF
    return (v != 0).mean() < 0.04

LIFE = '0eeffb6306921917e75545f37e4dcfcdd45933d9174a85ce632923ed51edc433'   # SHA-256 of which status bar dots are lit (rows 198-205, columns 24-55)
def in_stage(g):
    import numpy as np
    return hashlib.sha256(np.packbits(g.rows()[198:206, 24:56] != 0).tobytes()).hexdigest() == LIFE

def explore(g, start, outdir, limit=8000):
    os.makedirs(outdir, exist_ok=True)
    g.load(start); g.step(); seen, screens = {place(g)}, {}
    q, n = deque([(start, '')]), 0
    def note(path):
        s = g.r(0x2D)
        if s not in screens:
            f = '%s/s%02X.png' % (outdir, s); g.shot(f); screens[s] = f
            open(f[:-3] + 'st', 'wb').write(g.save()); print('screen %02X at step %d: %s' % (s, n, path), flush=True)
    note('')
    while q and n < limit:
        s, path = q.popleft()
        for d in ('up', 'down', 'left', 'right'):
            g.load(s); a = g.r(0x2D); g.hold(d); g.step(8); g.hold(); g.step(4); n += 1
            for _ in range(30):
                if not dark(g): break
                g.step(10)
            if abs((g.r(0x2D) & 15) - (a & 15)) > 1 or dark(g): g.step(120)
            if in_stage(g):
                g.step(60)
                if in_stage(g):
                    note(path + d[0]); print('ACTION STAGE at step', n, 'way', path + d[0]); g.shot(outdir + '/stage.png'); return path + d[0]
            k = place(g)
            if k not in seen:
                seen.add(k); q.append((g.save(), path + d[0])); note(path + d[0])
    print(n, 'steps', len(seen), 'places', len(screens), 'screens')
    ks = list(screens); im = [Image.open(screens[k]).convert('RGB') for k in ks]; w, h = im[0].size; W = 6
    S = Image.new('RGB', (W * w, (len(im) + W - 1) // W * h))
    for i, p in enumerate(im): S.paste(p, (i % W * w, i // W * h))
    S.save(outdir + '/sheet.png')

if __name__ == '__main__':
    g = new_game(); g.step(2)
    explore(g, open(sys.argv[1], 'rb').read(), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8000)
