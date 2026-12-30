"""Stitched picture of a top-down area with every place he can stand on: worldmap.py PIECE SCREENS OUT.png [seconds]
True place = camera ($AA/$AB, $AC + 240*$AD) + (136, 120). Also pickles {place: (state, way)} beside the picture."""
import sys, os, time, pickle
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
import walk, numpy as np
from PIL import Image, ImageDraw
a = sys.argv; g = Journey(int(a[1])).g; ok = {int(v, 16) for v in a[2].split(',')}; T = float(a[4]) if len(a) > 4 else 90
D = dict(u='up', d='down', l='left', r='right')
def at(): return g.r16(0xAA) + 136, g.r(0xAC) + 240 * g.r(0xAD) + 120
def key(): x, y = at(); return x // 16, y // 16
def pic():
    v = g.rows().astype(int); return np.dstack([(v >> 11) * 8, (v >> 5 & 63) * 4, (v & 31) * 8]).astype('uint8') if g.bpp == 2 else np.dstack([v >> 16 & 255, v >> 8 & 255, v & 255]).astype('uint8')
g.step(1); M = {}; C = {key(): (g.save(), '')}; q = deque([key()]); t0 = time.time()
while q and time.time() - t0 < T:
    k = q.popleft(); s, path = C[k]; g.load(s); g.step(1); x, y = at(); X, Y = x // 128, y // 112
    if (X, Y) not in M: M[X, Y] = (x - 136, y - 120, pic()[8:232, 8:248])
    for c in 'udlr':
        g.load(s); g.hold(D[c]); g.step(8); g.hold(); g.step(4)
        if g.r(0x2D) not in ok and g.r(0x2B) not in ok or walk.dark(g): continue
        n = key()
        if n not in C and abs(n[0] - k[0]) + abs(n[1] - k[1]) <= 2: C[n] = (g.save(), path + c); q.append(n)
x0 = min(v[0] for v in M.values()); y0 = min(v[1] for v in M.values()); I = Image.new('RGB', (max(v[0] for v in M.values()) - x0 + 256, max(v[1] for v in M.values()) - y0 + 240))
for vx, vy, p in M.values(): I.paste(Image.fromarray(p), (vx - x0 + 8, vy - y0 + 8))
d = ImageDraw.Draw(I)
for x, y in C: d.rectangle([x * 16 - x0 + 5, y * 16 - y0 + 5, x * 16 - x0 + 9, y * 16 - y0 + 9], fill=(255, 255, 0))
I.save(a[3]); pickle.dump((x0, y0, C), open(a[3][:-4] + '.pkl', 'wb')); print(len(C), 'places, picture origin', x0, y0, I.size, '%d s' % (time.time() - t0))
