"""Is the library the same machine as the recompiled game? Plays an input file and compares CPU RAM hashes through the
picture and state of both: core_check.py INPUT FRAMES PICTURE.png (a --screenshot of the recomp at that frame)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['GQ2_CORE'] = 'recomp'
from pw import new_game
from PIL import Image
import numpy as np
steps = [l.split(None, 1) for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; end = int(sys.argv[2]); g = new_game(); t = time.time()
for i, (f, k) in enumerate(steps):
    f = int(f); k = k.strip(); nxt = int(steps[i + 1][0]) if i + 1 < len(steps) else end
    if f >= end: break
    g.hold('' if k == '-' else k.lower()); g.step(min(nxt, end) - f)
dt = time.time() - t; b = np.array(Image.open(sys.argv[3]).convert('RGB')); g.shot('/tmp/gq2_core.png'); a = np.array(Image.open('/tmp/gq2_core.png'))
print(g.n, 'frames,', int(g.n / dt), 'a second; pixels different:', int((a != b).any(2).sum()))
t = time.time(); s = [g.save() for _ in range(50)]; t1 = time.time(); [g.load(x) for x in s]; print('state %d bytes, save %.1f ms, load %.1f ms' % (len(s[0]), (t1 - t) * 20, (time.time() - t1) * 20))
