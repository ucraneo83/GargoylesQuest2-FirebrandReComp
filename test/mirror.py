"""One room of the Labyrinth of Mirrors: to the mirror, through it, then a map of the next room (his own coordinates).
  mirror.py PIECE START_Y X Y [X Y ...]   saves PIECE+1 (at the mirror) and PIECE+2 (next room); map test/qrun/mNN.png"""
import sys, os, pickle, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['MIRRORS'] = '1'
from journey import Journey
n = int(sys.argv[1]); a, b = n + 1, n + 2
def run(*c): r = subprocess.run([sys.executable] + [str(x) for x in c], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr[-400:]
code, t = run('test/dostage.py', n, '-', sys.argv[2], os.environ.get('SEC', '60'), 3, *sys.argv[3:]); print(t)
if code: sys.exit(1)
code, t = run('test/door.py', a, 0); print(t)
if code or 'through' not in t: sys.exit(1)
g = Journey(b).g; print('piece', b, 'starts at', g.r(0x32), g.r(0x34))
print(run('test/stage.py', 'test/journey/%d.st' % b, 'test/qrun/p%d' % b, os.environ.get('EXPLORE', '45'), 1)[1].splitlines()[0])
k = pickle.load(open('test/qrun/p%d/cells.pkl' % b, 'rb')); xs = [c[0] * 16 for c in k]; ys = [c[1] * 16 for c in k]
print(run('test/stagemap.py', 'test/qrun/p%d' % b, min(xs) - 60, max(xs) + 80, min(ys) - 50, max(ys) + 60, 'test/qrun/m%d.png' % b, 1)[1])
