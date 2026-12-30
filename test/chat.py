"""Talks to whoever is next to him, however they walk about: chat.py PIECE NEW PRESSES [no]
Tries the four directions after ever longer waits until a text box opens, then presses A PRESSES times (with 'no': B once at
the end instead of the last A). Pictures in test/qrun/visit.png."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from PIL import Image
D = dict(u='up', d='down', l='left', r='right'); a = sys.argv; j = Journey(int(a[1])); g = j.g; g.step(1); s0 = g.save(); im = []
box = lambda: int((g.rows()[150:216, 24:168] == 0).mean() * 100); found = None
for w in range(0, 900, 20):
    for c in 'udlr':
        g.load(s0); g.hold(); g.step(w + 1); g.hold(D[c]); g.step(2); g.hold(); g.step(12); b = box(); g.hold('a'); g.step(6); g.hold(); g.step(60)
        if box() > 75 and box() > b + 25: found = w, c; break
    if found: break
print('found', found)
if not found: sys.exit(1)
def snap(): g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy())
j = Journey(int(a[1])); g = j.g; j.do('', found[0] + 2); j.do(D[found[1]], 2); j.do('', 12)
for i in range(int(a[3])): j.do('a', 6); j.do('', 110); snap()
if len(a) > 4: j.do('b', 6); j.do('', 110); snap()
j.save(int(a[2])); W = 7; S = Image.new('RGB', (W * 256, (len(im) + W - 1) // W * 240)); [S.paste(q, (i % W * 256, i // W * 240)) for i, q in enumerate(im)]; S.save('test/qrun/visit.png')
print('life', g.r(0x38), g.r(0x36), 'lives', g.r(0x39))
