"""Presses A through whatever is said, a picture each time, then saves: readon.py PIECE NEW [presses]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from PIL import Image
import walk
j = Journey(int(sys.argv[1])); g = j.g; im = []; N = int(sys.argv[3]) if len(sys.argv) > 3 else 20
def snap(): g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy())
j.do('', 200); snap()
for i in range(N): j.do('a', 6); j.do('', 60); snap()
for _ in range(2): j.do('b', 6); j.do('', 40)
snap(); j.save(int(sys.argv[2])); W = 7; w, h = im[0].size; S = Image.new('RGB', (W * w, (len(im) + W - 1) // W * h))
for i, p in enumerate(im): S.paste(p, (i % W * w, i // W * h))
S.save('test/qrun/read.png'); print('%02X' % g.r(0x2D), 'stage' if walk.in_stage(g) else '')
