# password -> out of the house (route found by search on QuickNES) -> seeded roaming.
#   python3 test/mkroam.py NAME PASSWORD ROUTE SEED LAST_FRAME      writes test/roam_NAME.input
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkinput import Emit, password_segment
name, pw, route, seed, last = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
D = dict(u='UP', d='DOWN', l='LEFT', r='RIGHT')
e, R = Emit(), random.Random(seed)
password_segment(e, pw)
e.wait(120)
for c in route:
    e.wait(1); e.press(D[c], 8, 4)
e.wait(150)
while e.f < last - 80:
    e.press(R.choice(('DOWN', 'LEFT', 'RIGHT', 'UP', 'DOWN+A', 'RIGHT+A', 'LEFT+B')), R.choice((16, 32, 48, 64)), 4)
    if R.random() < .3:
        e.press('A', 4, 20)
    if R.random() < .15:
        e.press('B', 4, 12)
open('test/roam_%s.input' % name, 'w').write('# password %s, route out %s, roaming seed %d (made by mkroam.py)\n' % (pw, route, seed) + e.text())
