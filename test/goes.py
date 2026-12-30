"""Like enter.py, but watches where he really is: people in towns block steps. After every step the way on is taken from the
map again (breadth first over the map's places), so a blocked step costs a step, not the way.  goes.py PIECE MAP.pkl PX PY DIRS NEW"""
import sys, os, pickle
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
import walk
a = sys.argv; j = Journey(int(a[1])); g = j.g; g.step(0); x0, y0, C = pickle.load(open(a[2], 'rb')); px, py = int(a[3]), int(a[4])
goal = min(C, key=lambda k: abs(k[0] * 16 - x0 + 7 - px) + abs(k[1] * 16 - y0 + 7 - py))
N = dict(u=(0, -1), d=(0, 1), l=(-1, 0), r=(1, 0)); at = lambda: ((g.r16(0xAA) + 136) // 16, (g.r(0xAC) + 240 * g.r(0xAD) + 120) // 16)
def way(k):
    q = deque([(k, '')]); seen = {k}
    while q:
        k, p = q.popleft()
        if k == goal: return p
        for c, (dx, dy) in N.items():
            n = k[0] + dx, k[1] + dy
            if n in C and n not in seen: seen.add(n); q.append((n, p + c))
blocked = 0
for i in range(600):
    k = at()
    if k == goal: break
    p = way(k)
    if p is None: print('left the place early'); a[5] = ''; break
    if "-v" in a: print(k[0] * 16 - x0 + 7, k[1] * 16 - y0 + 7, p[:12])
    j.walk(p[0])
    if at() == k: blocked += 1; j.do('', 10)
else: sys.exit('never got there')
print('at', at()[0] * 16 - x0 + 7, at()[1] * 16 - y0 + 7, 'steps', i, 'blocked', blocked); p = at()
for c in a[5]:
    q = at(); j.walk(c)
    if abs(at()[0] - q[0]) + abs(at()[1] - q[1]) > 3 or walk.in_stage(g): print('changed'); break
j.do('', 150); j.save(int(a[6])); print('%02X' % g.r(0x2D), 'stage' if walk.in_stage(g) else '')
