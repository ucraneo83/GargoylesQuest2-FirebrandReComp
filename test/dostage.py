"""Enter a stage from a top-down piece, find the way through, add both to the journey.
  dostage.py PIECE WAY_IN START_Y SECONDS TRIES X Y [X Y ...]
WAY_IN = steps like uur ('-' = already inside). Waypoints are level coordinates from a map; START_Y = his height on that
map at the start (x is the same as the game's). Saves PIECE+1 (inside) and PIECE+2 (after)."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey, D
import walk
a = sys.argv; n = int(a[1]); j = Journey(n); g = j.g
if a[2] != '-':
    for c in a[2]:
        j.walk(c)
        if walk.in_stage(g): break
    j.do('', 200)
    if not walk.in_stage(g): g.shot('test/qrun/noenter.png'); sys.exit('no stage entered, %02X' % g.r(0x2D))
    n += 1; j.save(n)
dy = g.r(0x34) - int(a[3]); aims = a[6:]; aims[1::2] = [y if '*' in y else str(int(y.rstrip('~!')) + dy) + '~' * ('~' in y) + '!' * ('!' in y) for y in aims[1::2]]; out = 'test/qrun/p%02d' % n
print('start', g.r(0x32), g.r(0x34), 'waypoints', ' '.join(aims), flush=True)
for seed in range(1, int(a[5]) + 1):
    r = subprocess.run([sys.executable, 'test/stage.py', D + '/%02d.st' % n, out, a[4], str(seed)] + aims, capture_output=True, text=True)
    print('\n'.join(l for l in r.stdout.splitlines() if not l.strip().startswith(tuple('-0123456789')) or 'tries' in l), r.stderr[-300:], flush=True)
    if os.path.exists(out + '/goal1.pkl'): break
else: sys.exit('not solved')
j.chain(out + '/goal1.pkl'); j.do('', 0 if '!' in aims[-1] else 400); j.save(n + 1); print('now', '%02X' % g.r(0x2D), 'in stage' if walk.in_stage(g) else 'outside')
