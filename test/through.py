"""Shoots a breakable wall open and goes through: random shots and steps from PIECE until he is DX pixels further; keeps the
furthest states.  through.py PIECE NEW DX [seconds]   (DX negative = to the left)"""
import sys, os, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
a = sys.argv; n = int(a[1]); dx = int(a[3]); T = float(a[4]) if len(a) > 4 else 60; j = Journey(n); g = j.g; random.seed(1); F = 'right' if dx > 0 else 'left'; B = 'left' if dx > 0 else 'right'
M = [(F + '+b', 5), (F, 6), (F, 16), ('b', 4), ('', 4), (F + '+a+b', 6), (F + '+a', 16), (F + '+a', 8), (B, 4), ('a+b', 6), ('', 10)]
hud = lambda: int((g.rows()[197:206, 20:150] != 0).sum()); H = hud(); beam = [(0, g.save(), [])]; t0 = time.time(); won = None; tries = 0
while time.time() - t0 < T and not won:
    new = []
    for d0, st, ch in beam:
        for _ in range(12):
            g.load(st); d = d0; x = g.r(0x32); c = []; tries += 1; ok = True
            for _ in range(random.randint(4, 16)):
                k, m = random.choice(M); g.hold(k); c.append((k, m))
                for _ in range(m):
                    if g.r(0x38): g.w(0x38, g.r(0x36))
                    g.step(); q = g.r(0x32); d += (q - x + 128) % 256 - 128; x = q
                    if g.r(0x30) == 6: ok = False; break
                if not ok: break
                if abs(d) >= abs(dx) and d * dx > 0: won = ch + c; break
            if won: break
            if ok and abs(hud() - H) < 60 or ok and random.random() < .1: new.append((d, g.save(), ch + c))
        if won: break
    # half by distance, half by chance: a wall half shot down does not show in the distance
    al = beam + new; al.sort(key=lambda s: -s[0] * (1 if dx > 0 else -1)); near = [s for s in al if abs(s[0] - al[0][0]) < 60]; beam = al[:6] + random.sample(near, min(18, len(near)))
print('through' if won else 'NOT through, furthest %d' % beam[0][0], tries, 'tries %d s' % (time.time() - t0))
if won:
    g.load(Journey(n).g.save()); j = Journey(n)
    for k, m in won: j.do(k, m)
    j.do('', 30); j.save(int(a[2])); print('state', j.g.r(0x30), 'at', j.g.r(0x32), j.g.r(0x34))
