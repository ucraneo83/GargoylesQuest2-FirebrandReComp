"""Walks to PX,PY of a worldmap picture, faces DIR, uses the tool in ROW and presses A through what follows; pictures in
test/qrun/visit.png.  usetool.py PIECE MAP.pkl PX PY DIR ROW NEWPIECE [presses]"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from menu import tap
from PIL import Image
a = sys.argv; j = Journey(int(a[1])); g = j.g; x0, y0, C = pickle.load(open(a[2], 'rb')); px, py = int(a[3]), int(a[4]); im = []
def snap(): g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy())
k = min(C, key=lambda k: abs(k[0] * 16 - x0 + 7 - px) + abs(k[1] * 16 - y0 + 7 - py)); j.walk(C[k][1]); j.walk(a[5]); snap()
tap(j, 'start'); tap(j, 'down'); tap(j, 'a'); snap()
for _ in range(int(a[6].rstrip('r'))): tap(j, 'down')
if a[6].endswith('r'): tap(j, 'right')   # 3r = fourth row, second column
snap(); tap(j, 'a')
for i in range(int(a[8]) if len(a) > 8 else 20): j.do('', 60); snap(); j.do('a', 6)
for _ in range(2): j.do('b', 6); j.do('', 60)
snap(); W = 6; w, h = im[0].size; T = Image.new('RGB', (W * w, (len(im) + W - 1) // W * h))
for i, p in enumerate(im): T.paste(p, (i % W * w, i // W * h))
T.save('test/qrun/visit.png'); j.save(int(a[7]))
