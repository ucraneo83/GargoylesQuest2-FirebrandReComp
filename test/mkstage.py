"""Writes test/stage1.input (power-on -> throne room -> town -> first action stage -> random play there) and
test/stage1_die.input (the same with the instant death forced three times), checked on QuickNES while writing."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game
from walk import dark
PATH = 'ddddddddddddddddddddddddudddddddrrrrrrrrrrdddddrrrdddrddlllllluuuuuurrruurrrrrrrrrrrrrrrrrrrrrru'
g = new_game(); out = []
def do(keys, n):
    out.append((g.n, keys.upper().replace('+', ' + ').replace(' ', '') or '-')); g.hold(keys); g.step(n)
do('', 440)
while g.n < 2100: do('start' if (g.n // 20) % 2 == 0 else 'a', 8); do('', 12)
do('', 60)
for _ in range(2): do('b', 6); do('', 40)
for c in PATH:
    a = g.r(0x2D); do(dict(u='up', d='down', l='left', r='right')[c], 8); do('', 4)
    while dark(g): do('', 10)
    if abs((g.r(0x2D) & 15) - (a & 15)) > 1: do('', 120)
do('', 200); start = g.n; g.shot('test/qrun/stage1_start.png'); print('stage from frame', start, 'life', g.r(0x38), 'lives', g.r(0x39))
random.seed(7); lives = g.r(0x39); lost = 0
while g.n < start + 6000:
    do(random.choice(['right', 'right', 'right+a', 'right+a', 'right+a', 'a', 'left+a', 'right+b', 'up+a']), random.randint(6, 40))
    lost += g.r(0x39) < lives; lives = g.r(0x39)
print('end', g.n, 'lives lost', lost)
lines = ['%d %s' % x for x in out]
open('test/stage1.input', 'w').write('# written by test/mkstage.py\n' + '\n'.join(lines) + '\n')
die = [(start + t, c) for t in (1500, 1530, 3000) for c in ('POKE 0038 00', 'POKE 0030 06')]
allv = sorted([(f, 0, k) for f, k in out] + [(f, 1, c) for f, c in die])
open('test/stage1_die.input', 'w').write('# written by test/mkstage.py\n' + '\n'.join('%d %s' % (f, k) for f, _, k in allv) + '\n')
