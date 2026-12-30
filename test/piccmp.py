"""LONG RUN (short). Pictures of the recomp against Mesen's on the same buttons:  piccmp.py INPUT MESEN_DIR LAST_FRAME [OUT.png]
Every Mesen picture is held against the recomp's pictures two frames either side; the two programs' colour tables differ,
so each recomp colour is first mapped to the Mesen colour it most often falls on. Prints the pictures with dots left over;
OUT gets the worst six side by side (recomp, Mesen, difference)."""
import sys, os, glob, re, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['GQ2_CORE'] = 'recomp'
from pw import new_game
P = {int(re.search(r'm(\d+)', os.path.basename(p))[1]): p for p in glob.glob(sys.argv[2] + '/m*.png')}; last = int(sys.argv[3])
def pic(p): a = np.asarray(Image.open(p).convert('RGB').resize((256, 240), 0)).astype(np.uint32); return a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]
def left(r, m):
    o = np.zeros(r.shape, bool)
    for c in np.unique(r):
        at = r == c; v, n = np.unique(m[at], return_counts=True); o |= at & (m != v[n.argmax()])
    return o
g = new_game(); S = [l.split(None, 1) for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; i = 0; keep = {}; res = []
for f in range(last + 3):
    while i < len(S) and int(S[i][0]) <= f: k = S[i][1].strip().lower(); g.hold('' if k == '-' else k); i += 1
    g.step(1, god=1); keep[f] = g.rows().copy(); keep.pop(f - 5, None)
    if f - 2 in P:
        m = pic(P[f - 2]); n, d = min((int(left(r, m).sum()), abs(x - f + 2) * 10 + (x > f - 2), ) for x, r in keep.items()); b = f - 2 + (d // 10) * (1 if d % 10 else -1)
        res.append((n, f - 2, b - f + 2, keep[b], m))
bad = [r for r in res if r[0]]; print('%d pictures, %d the same dot for dot' % (len(res), len(res) - len(bad)))
print('shifts used:', {s: sum(1 for r in res if r[2] == s) for s in range(-2, 3)})
for n, f, s, *_ in bad: print('frame %d: %d dots differ (shift %+d)' % (f, n, s))
if len(sys.argv) > 4 and bad:
    W = Image.new('RGB', (768, 240 * min(6, len(bad))))
    for y, (n, f, s, r, m) in enumerate(sorted(bad, key=lambda t: -t[0])[:6]):
        for x, a in enumerate((r, m, left(r, m) * 0xFFFFFF)): a = a.astype(np.uint32); W.paste(Image.fromarray(np.stack([a >> 16 & 255, a >> 8 & 255, a & 255], -1).astype(np.uint8)), (x * 256, y * 240))
    W.save(sys.argv[4])
