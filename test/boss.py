"""Finds a winning fight for journey piece N on QuickNES (God mode rules on): boss.py N OUT.pkl [life address(es), hex: 41D or 41D+41E] [seconds]
Keeps the best few states (least boss life, then fewest frames) and tries random moves from them. $30 = 7 means won."""
import sys, os, random, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
n, out = int(sys.argv[1]), sys.argv[2]; HP = [int(v, 16) for v in sys.argv[3].split('+')] if len(sys.argv) > 3 else [0x41D]; T = float(sys.argv[4]) if len(sys.argv) > 4 else 100
g = Journey(n).g; life = lambda: sum(g.r(v) for v in HP); SLOW = hasattr(g, 'joy') and hasattr(getattr(g, 'L', None), 'gq2_step'); random.seed(1); beam = [(life(), 0, g.save(), [])]; t0 = time.time(); start = life(); won = None
while time.time() - t0 < T and not won:
    new = []
    for hp, f, st, ch in beam:
        for _ in range(5 if SLOW else 10):
            g.load(st); c = []; low = hp; dead = 0
            for _ in range(8):
                k, m = random.choice(['left', 'right', 'left+b', 'right+b', 'b', 'b', 'a+b', 'left+a+b', 'right+a+b', '', 'left+a', 'right+a']), random.choice([4, 8, 12, 24])
                g.hold(k); c.append((k, m))
                if SLOW: g.step(m, god=1)
                else:
                  for _ in range(m):
                    if g.r(0x38): g.w(0x38, g.r(0x36))
                    g.step()
                if g.r(0x30) == 7: won = ch + c; break
                if g.r(0x30) == 6: dead = 1; break
            if won: break
            if not dead: new.append((life(), f + sum(x[1] for x in c), g.save(), ch + c))
        if won: break
    if won: break
    hist = {}
    for x in sorted(beam + new, key=lambda x: (x[0], x[1] + random.random() * 400)): hist.setdefault(x[0], []).append(x)
    old = beam[0][0]; beam = [x for h in sorted(hist)[:3] for x in hist[h][:3 if SLOW else 6]]
    if beam[0][0] < old: print('boss life', beam[0][0], 'after', beam[0][1], 'frames', flush=True)
    if beam[0][0] == 0:   # wait for the end of the fight
        g.load(beam[0][2]); c = []
        for _ in range(100):
            g.hold(''); g.step(10); c.append(('', 10))
            if g.r(0x30) == 7: won = beam[0][3] + c; break
        else: won = beam[0][3] + c; print('boss life 0, but no win state; state', g.r(0x30))
print('won' if won else 'not won', '%d s' % (time.time() - t0))
if won: pickle.dump(won, open(out, 'wb')); g.shot(out[:-4] + '.png')
