"""God mode rules for GQ2, tried on QuickNES before they go into the recomp (LONG RUN, about a minute).
$36 = maximum life, $38 = life, $39 = lives, $30 = Firebrand's state (6 = dying).
Rule 1: before every frame life = maximum. Rule 2: the instant death writes life 0 and state 6 itself, so when that
is seen, go back to the last moment he stood still; if he dies again within 2 s, to an older one.
  python3 test/godmode.py START.st [plays] [frames]   (START.st inside an action stage)"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game

class God:
    def __init__(s): s.safe, s.last, s.still, s.back = [], -999, 0, 0
    def before(s, g):
        if 1 <= g.r(0x36) <= 8 and g.r(0x38): g.w(0x38, g.r(0x36))
    def after(s, g, f):
        if g.r(0x30) == 6 and g.r(0x38) == 0:
            if f - s.last < 120 and len(s.safe) > 1: s.safe.pop()
            s.last = f; s.back += 1
            if s.safe: g.load(s.safe[-1])
            return True
        k = (g.r(0x30), g.r(0x204))
        s.still = s.still + 1 if getattr(s, 'k', None) == k else 0; s.k = k
        if s.still == 20: s.safe = (s.safe + [g.save()])[-8:]; s.still = 0

def play(g, st, seed, frames, hold, back, seen=None):
    random.seed(seed); g.load(st); g.step(60); god = God(); god.safe = [g.save()]
    f, lost, lives, instant, prev = 0, 0, g.r(0x39), 0, g.r(0x38)
    while f < frames:
        g.hold(random.choice(['right', 'right', 'right+a', 'right+a', 'right+a', 'a', 'left+a', 'right+b', 'up+a']))
        for _ in range(random.randint(6, 40)):
            if hold: god.before(g)
            g.step(); f += 1; v = g.r(0x38)
            if v == 0 and prev >= 2:
                instant += 1
                if seen is not None and len(seen) < 6: g.shot('test/qrun/pit%d.png' % len(seen)); seen.append((seed, f))
            prev = v
            if back: 
                if god.after(g, f): prev = g.r(0x38)
            if g.r(0x39) < lives: lost += 1
            lives = g.r(0x39)
    return lost, instant, god.back

if __name__ == '__main__':
    g = new_game(); g.step(2); st = open(sys.argv[1], 'rb').read()
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10; fr = int(sys.argv[3]) if len(sys.argv) > 3 else 8000
    for name, h, b in (('off', 0, 0), ('hold only', 1, 0), ('hold + put back', 1, 1)):
        seen = []; r = [play(g, st, s, fr, h, b, seen) for s in range(n)]
        print('%-16s lives lost %d, instant deaths %d, put back %d' % (name, *map(sum, zip(*r))), seen, flush=True)
