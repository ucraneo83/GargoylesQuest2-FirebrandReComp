"""Talks to people: visit.py PIECE MAP.pkl PX PY DIRECTION [NEWPIECE]: walks to the place at PX,PY of a worldmap picture,
goes on in DIRECTION (u d l r, may be several steps), presses A through the talk, and shows it as visit.png."""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from PIL import Image
import walk
a = sys.argv; j = Journey(int(a[1])); g = j.g; x0, y0, C = pickle.load(open(a[2], 'rb')); px, py = int(a[3]), int(a[4]); im = []
def snap(): g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy())
k = min(C, key=lambda k: abs(k[0] * 16 - x0 + 7 - px) + abs(k[1] * 16 - y0 + 7 - py)); print('at', k[0] * 16 - x0 + 7, k[1] * 16 - y0 + 7, 'way', C[k][1]); j.walk(C[k][1]); j.walk(a[5]); snap()
last = None; same = 0; v0 = g.rows()[150:216, 20:170].tobytes()
for i in range(40):
    j.do('a', 6); j.do('', 54); snap(); v = g.rows()[150:216, 20:170].tobytes(); same = same + 1 if v == last else 0; last = v
    if walk.in_stage(g) or same > 3 or (i > 1 and v == v0): break
for _ in range(2): j.do('b', 6); j.do('', 40)
snap(); print(hex(g.r(0x2D)), 'stage' if walk.in_stage(g) else ''); W = 8; w, h = im[0].size; S = Image.new('RGB', (W * w, (len(im) + W - 1) // W * h))
for i, p in enumerate(im): S.paste(p, (i % W * w, i // W * h))
S.save('test/qrun/visit.png')
if len(a) > 6: j.save(int(a[6]))
