"""Adds a won fight to the journey and films its end: afterboss.py PIECE FIGHT.pkl"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from PIL import Image
n = int(sys.argv[1]); j = Journey(n); g = j.g; im = []; ch = pickle.load(open(sys.argv[2], 'rb'))
def snap(): g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy())
while ch and ch[-1] == ('', 10): ch.pop()
for i, (k, c) in enumerate(ch):
    j.do(k, c)
    if i % max(1, len(ch) // 12) == 0: snap()
for i in range(16): j.do('', 25); snap()
j.save(n + 1); W = 7; w, h = im[0].size; S = Image.new('RGB', (W * w, (len(im) + W - 1) // W * h))
for i, p in enumerate(im): S.paste(p, (i % W * w, i // W * h))
S.save('test/qrun/fight.png'); print('state', g.r(0x30), 'at', g.r(0x32), g.r(0x34))
