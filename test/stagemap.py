"""Stitches the pictures of all places stage.py reached into one map: stagemap.py OUTDIR X0 X1 Y0 Y1 OUT.png [scale]"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game
from PIL import Image, ImageDraw
import numpy as np
d = pickle.load(open(sys.argv[1] + '/cells.pkl', 'rb')); x0, x1, y0, y1 = map(int, sys.argv[2:6]); sc = int(sys.argv[7]) if len(sys.argv) > 7 else 1
g = new_game(); g.step(2); M = np.zeros((y1 - y0, x1 - x0, 3), 'uint8')
for k, (st, p) in d.items():
    if not (x0 - 130 < p[0] < x1 + 130 and y0 - 100 < p[1] < y1 + 100): continue
    a = None; g.load(st); a = g.r(0x32), g.r(0x34); g.hold(''); g.step(1); b = g.r(0x32), g.r(0x34)
    q = p[0] + (b[0] - a[0] + 128) % 256 - 128, p[1] + (b[1] - a[1] + 120) % 240 - 120
    g.shot('test/qrun/t.png'); im = np.array(Image.open('test/qrun/t.png').convert('RGB'))[10:186, 10:250]
    X = q[0] - (g.r(0x32) - g.r(0xAA)) % 256 + 10 - x0; Y = q[1] - (g.r(0x34) - g.r(0xAC)) % 240 + 10 - y0
    ay, ax = max(0, -Y), max(0, -X); im = im[ay:, ax:]; Y, X = max(0, Y), max(0, X); T = M[Y:Y + im.shape[0], X:X + im.shape[1]]
    if T.size: im = im[:T.shape[0], :T.shape[1]]; T[...] = np.maximum(T, im)
I = Image.fromarray(M).resize((M.shape[1] * sc, M.shape[0] * sc), 0); D = ImageDraw.Draw(I)
for x in range((x0 + 63) // 64 * 64, x1, 64): D.line([((x - x0) * sc, 0), ((x - x0) * sc, I.height)], fill=(255, 255, 0)); D.text(((x - x0) * sc + 2, 2), str(x), fill=(255, 255, 0))
for y in range((y0 + 63) // 64 * 64, y1, 64): D.line([(0, (y - y0) * sc), (I.width, (y - y0) * sc)], fill=(255, 255, 0)); D.text((2, (y - y0) * sc + 2), str(y), fill=(255, 255, 0))
I.save(sys.argv[6])
