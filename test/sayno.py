"""Talks to someone and answers NO: sayno.py PIECE MAP.pkl PX PY DIR PRESSES NEWPIECE  (PRESSES = A presses until the YES/NO box
shows, see visit.py). Pictures in test/qrun/visit.png."""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from PIL import Image
a = sys.argv; j = Journey(int(a[1])); g = j.g; x0, y0, C = pickle.load(open(a[2], 'rb')); px, py = int(a[3]), int(a[4]); im = []
def snap(): g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy())
k = min(C, key=lambda k: abs(k[0] * 16 - x0 + 7 - px) + abs(k[1] * 16 - y0 + 7 - py)); j.walk(C[k][1]); j.walk(a[5])
for _ in range(int(a[6])): j.do('a', 6); j.do('', 54)
j.do('', 30); j.do('down', 6); j.do('', 20); snap()
for _ in range(14): j.do('a', 6); j.do('', 60); snap()
for _ in range(2): j.do('b', 6); j.do('', 40)
snap(); T = Image.new('RGB', (8 * 256, 240 * ((len(im) + 7) // 8)))
for i, p in enumerate(im): T.paste(p, (i % 8 * 256, i // 8 * 240))
T.save('test/qrun/visit.png'); j.save(int(a[7]))
