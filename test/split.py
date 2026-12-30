"""All 2 KB of memory, recomp against Mesen, in short stretches: which bytes differ, and from which frame?
  split.py INPUT MESEN_DIR SHIFT   (MESEN_DIR/full.txt from oracle_nes.lua with FULL=a-b,c-d; Mesen's frame = ours + SHIFT)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['GQ2_CORE'] = 'recomp'
from pw import new_game
D = int(sys.argv[3]); M = {int(l.split()[0]): bytes.fromhex(l.split()[1]) for l in open(sys.argv[2] + '/full.txt')}; g = new_game()
steps = [l.split(None, 1) for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; i = 0; old = None
for f in range(max(M) + 1):
    while i < len(steps) and int(steps[i][0]) <= f: k = steps[i][1].strip().lower(); g.hold('' if k == '-' else k); i += 1
    g.step(1, god=1)
    if f + D in M:
        r = bytes(g.ram); d = {a: (r[a], M[f + D][a]) for a in range(2048) if r[a] != M[f + D][a]}
        if set(d) != old or 0 < len(d) < 9:
            print(f, len(d), ' '.join('%03X:%02X/%02X' % (a, *d[a]) for a in list(d)[:24]))
        old = set(d)
