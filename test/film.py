"""Walks to PX,PY of a worldmap picture, goes on in DIRS, presses A every 70 frames for A_PRESSES times, then only watches for
WATCH frames; a picture each time something changed: test/qrun/filmN.png (40 a sheet).  film.py PIECE MAP.pkl PX PY DIRS A_PRESSES WATCH NEW"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from PIL import Image
a = sys.argv; j = Journey(int(a[1])); g = j.g; x0, y0, C = pickle.load(open(a[2], 'rb')); px, py = int(a[3]), int(a[4]); im = []; last = b''
k = min(C, key=lambda k: abs(k[0] * 16 - x0 + 7 - px) + abs(k[1] * 16 - y0 + 7 - py)); j.walk(C[k][1]); j.walk(a[5])
def snap():
    global last
    v = g.rows().tobytes()
    if v != last: g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy()); last = v
for _ in range(int(a[6])): j.do('a', 6); j.do('', 64); snap()
n = int(a[7])
for f in range(0, n, 60): j.do('', 60); snap()
j.save(int(a[8])); W = 8
for s in range(0, len(im), 40):
    p = im[s:s + 40]; S = Image.new('RGB', (W * 256, 5 * 240))
    for i, q in enumerate(p): S.paste(q, (i % W * 256, i // W * 240))
    S.save('test/qrun/film%d.png' % (s // 40))
print(len(im), 'pictures')
