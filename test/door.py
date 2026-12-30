"""Walks DX pixels (left -, right +) on the ground and presses up at a door; tries a few pixels around. door.py PIECE DX"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
n, dx = int(sys.argv[1]), int(sys.argv[2]); j = Journey(n); g = j.g; j.do('', 20)
if g.r(0x30) == 3:   # clinging: jump off, away from the wall
    b, m = g.save(), len(j.log)
    for k in ('left', 'right'):
        g.load(b); j.log = j.log[:m]; j.do(k + '+a', 5); j.do('', 70)
        if g.r(0x30) != 3: break
X = g.r(0x32); st = g.save(); L = len(j.log); x0 = g.r(0x32); y0 = g.r(0x34); s0 = g.r(0x2D)
for e in (0, 4, -4, 8, -8, 12, -12, 16, -16, 20, -20):
    g.load(st); j.log = j.log[:L]; d = 0; p = x0; stuck = 0
    while abs(d - dx - e) > 1 and stuck < 400: j.do('left' if d > dx + e else 'right', 1); q = g.r(0x32); d += (q - p + 128) % 256 - 128; p = q; stuck += 1
    j.do('', 12); c = (g.r(0x32), g.r(0x34)); j.do('up', 16); j.do('', 200)
    if abs((g.r(0x32) - c[0] + 128) % 256 - 128) > 6 or g.r(0x34) != c[1]: print('through the door at', d); break
else: sys.exit('no door found')
j.save(n + 1)
