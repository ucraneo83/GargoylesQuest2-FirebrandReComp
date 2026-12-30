"""Where do the recomp and Mesen part on the same buttons? ramcmp.py INPUT MESEN_DIR FRAMES
Plays INPUT on the recomp's own core (build-core, God mode rule 1) and compares eight bytes a frame with Mesen's ram.txt.
Tries small frame shifts. Prints the first frame from which they stay apart, and every short difference before."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['GQ2_CORE'] = 'recomp'
from pw import new_game
A = [0x30, 0x32, 0x34, 0xAA, 0xAC, 0x38, 0x39, 0x2D]
M = [bytes(int(x, 16) for x in l.split()) for l in open(sys.argv[2] + '/ram.txt')]; end = min(int(sys.argv[3]), len(M)); g = new_game(); R = []
steps = [l.split(None, 1) for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; i = 0
for f in range(end):
    while i < len(steps) and int(steps[i][0]) <= f: k = steps[i][1].strip().lower(); g.hold('' if k == '-' else k); i += 1
    g.step(1, god=1); m = g.ram; R.append(bytes(m[a] for a in A))
for d in (-3, -2, -1, 0, 1, 2, 3):
    p = [(R[f], M[f + d]) for f in range(5, end - 5)]; bad = [f + 5 for f, (a, b) in enumerate(p) if a[:5] != b[:5]]
    first = next((f for f in bad if sum(1 for x in range(f, min(f + 120, end - 5)) if R[x][:5] != M[x + d][:5]) > 100), None)
    print('shift %+d: %d frames differ, first lasting difference at %s' % (d, len(bad), first))
