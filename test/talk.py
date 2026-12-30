"""From a journey piece, walks everywhere (top-down) and presses A at every new place; reports each place where that opens
a box or a stage, with a picture.  talk.py PIECE OUTDIR SECONDS [stop]   (stop = end at the first stage)"""
import sys, os, time, pickle
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
import walk
g = Journey(int(sys.argv[1])).g; out = sys.argv[2]; T = float(sys.argv[3]); os.makedirs(out, exist_ok=True)
D = dict(u='up', d='down', l='left', r='right'); g.step(1); seen = {walk.place(g)}; q = deque([(g.save(), '')]); t0 = time.time(); found = 0
def box(): return (g.rows()[150:216, 20:170] != 0).mean() < .2 and not walk.dark(g)
while q and time.time() - t0 < T:
    s, path = q.popleft()
    for c in 'udlr':
        g.load(s); a = g.r(0x2D); g.hold(D[c]); g.step(8); g.hold(); g.step(4)
        for _ in range(30):
            if not walk.dark(g): break
            g.step(10)
        if abs((g.r(0x2D) & 15) - (a & 15)) > 1: g.step(120)
        k = walk.place(g); blocked = k in seen
        if not blocked: seen.add(k); st = g.save(); q.append((st, path + c))
        if (blocked and (k, c) not in seen and k == walk.place(g)):
            seen.add((k, c)); g.press('a', 6, 50)   # facing something he cannot walk into
            stage = walk.in_stage(g)
            if stage or box():
                found += 1; g.step(60); g.shot('%s/t%02d.png' % (out, found)); print(found, 'STAGE' if walk.in_stage(g) else 'box', '%02X' % g.r(0x2D), path + c + 'A', flush=True)
                if stage: sys.exit()
print(len(seen), 'places,', found, 'found, %d s' % (time.time() - t0))
