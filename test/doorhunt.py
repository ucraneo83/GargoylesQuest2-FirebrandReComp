"""Finds a way into a door with enemies about: random fighting moves, then stands at the door and presses up; the room counts
as changed when the picture goes dark or he jumps away.  doorhunt.py PIECE DX SECONDS   (DX = pixels to the door) saves PIECE+1"""
import sys, os, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
n, dx, T = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); j = Journey(n); g = j.g; random.seed(1)
st, L = g.save(), len(j.log); t0 = time.time(); X0 = g.r(0x32); tries = 0
def dark(): return int((g.rows()[16:180, 16:240] != 0).sum()) < 500
while time.time() - t0 < T:
    g.load(st); j.log = j.log[:L]; tries += 1; d = 0; p = X0
    def go(k, m):
        global d, p
        j.do(k, m); q = g.r(0x32); d += (q - p + 128) % 256 - 128; p = q
    for _ in range(random.randint(0, 12)): go(random.choice(['right+b', 'left+b', 'b', 'right', 'left', 'a+b', '', 'right+a']), random.choice([4, 8, 16, 24]))
    aim = dx + random.randint(-10, 10)
    for _ in range(300):
        if g.r(0x30) not in (0, 1, 2, 3) or abs(d - aim) <= 1 and g.r(0x30) == 0: break
        go('left' if d > aim else 'right', 1)
    if abs(d - aim) > 1 or g.r(0x30) != 0: continue
    j.do('', 4); j.do('up', 10); hit = False
    for _ in range(20):
        j.do('', 6); hit = hit or dark()
        if hit or g.r(0x30) == 5: break
    if hit: j.do('', 200); print('through at', d, 'try', tries, 'state', g.r(0x30), 'at', g.r(0x32), g.r(0x34), [g.r(0x418 + i) for i in range(8)]); j.save(n + 1); break
else: print('not found,', tries, 'tries')
