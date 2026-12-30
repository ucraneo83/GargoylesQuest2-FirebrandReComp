"""Walks to PX,PY on a worldmap picture, then on in DIRECTION until the place changes; saves NEW. enter.py PIECE MAP.pkl PX PY DIR NEW"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
import walk
a = sys.argv; j = Journey(int(a[1])); g = j.g; x0, y0, C = pickle.load(open(a[2], 'rb')); px, py = int(a[3]), int(a[4])
k = min(C, key=lambda k: abs(k[0] * 16 - x0 + 7 - px) + abs(k[1] * 16 - y0 + 7 - py)); j.walk(C[k][1]); print('at', k[0] * 16 - x0 + 7, k[1] * 16 - y0 + 7, 'way', C[k][1])
at = lambda: (g.r16(0xAA), g.r(0xAC) + 240 * g.r(0xAD))
for c in a[5]:
    p = at(); j.walk(c); q = at()
    if abs(p[0] - q[0]) + abs(p[1] - q[1]) > 60 or walk.in_stage(g): print('changed'); break
j.do('', 150); j.save(int(a[6])); print('%02X' % g.r(0x2D), 'stage' if walk.in_stage(g) else '')
