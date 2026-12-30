"""Pictures of the recompiled game beside QuickNES at the same frame of a journey: lookat.py NN  -> test/cov/jNN/look_*.png
Top row recompiled game, row below QuickNES. Prints for every picture how alike they are (0 = same brightness edges)."""
import sys, os, glob, re, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game
from PIL import Image
import numpy as np
n = sys.argv[1]; O = 'test/cov/j%s' % n
shots = {int(m.group(1)): f for f in glob.glob(O + '/s*.png') if (m := re.search(r's\D*(\d+)\.png$', f))}
g = new_game(); log = pickle.load(open('test/journey/%s.pkl' % n, 'rb')); ref = {}
for k, c in log:
    g.hold(k)
    for _ in range(c):
        if g.r(0x38) and 1 <= g.r(0x36) <= 8: g.w(0x38, g.r(0x36))
        g.step()
        for d in (0,):
            if g.n in shots: g.shot('test/qrun/t.png'); ref[g.n] = Image.open('test/qrun/t.png').convert('RGB').copy()
def shape(im):   # colour tables differ between the programs: compare where neighbouring pixels differ, not colours
    a = np.array(im).astype(int)[10:230, 10:246]; return np.abs(np.diff(a, axis=1)).sum(2) > 24
fr = sorted(set(shots) & set(ref)); bad = []
for f in fr:
    a, b = Image.open(shots[f]).convert('RGB'), ref[f]
    d = float((shape(a) != shape(b)).mean()); 
    if d > .03: bad.append((f, round(d, 3)))
print(len(fr), 'pairs;', len(bad), 'unlike:', bad[:60])
W = 7
for s in range(0, len(fr), 21):
    part = fr[s:s + 21]; w, h = ref[fr[0]].size; S = Image.new('RGB', (W * w, 6 * h))
    for i, f in enumerate(part):
        S.paste(Image.open(shots[f]).convert('RGB'), (i % W * w, i // W * 2 * h)); S.paste(ref[f], (i % W * w, (i // W * 2 + 1) * h))
    S.save(O + '/look_%02d.png' % (s // 21))
