"""Presses A until the talk is over and he can walk again, then saves: hush.py PIECE NEW [most presses]. Picture read.png"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
from PIL import Image
a = sys.argv; j = Journey(int(a[1])); g = j.g; im = []; at = lambda: (g.r16(0xAA), g.r(0xAC), g.r(0xAD))
def free():   # can he step in any direction?
    s = g.save(); p = at(); r = False
    for k in ('down', 'left', 'right', 'up'):
        g.load(s); g.hold(k); g.step(10); g.hold(); g.step(4); r = r or at() != p
    g.load(s); return r
def snap(): g.shot('test/qrun/t.png'); im.append(Image.open('test/qrun/t.png').convert('RGB').copy())
j.do('', 60); snap(); ok = free()
for i in range(int(a[3]) if len(a) > 3 else 60):
    if ok: break
    j.do('a', 6); j.do('', 60); snap(); ok = free()
W = 8; S = Image.new('RGB', (W * 256, (len(im) + W - 1) // W * 240))
for i, p in enumerate(im): S.paste(p, (i % W * 256, i // W * 240))
S.save('test/qrun/read.png'); print('free after' if ok else 'STILL TALKING after', len(im) - 1, 'presses'); j.save(int(a[2]))
