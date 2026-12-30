"""Map of everything stage.py reached from a piece: view.py PIECE OUT.png [scale]"""
import sys, os, pickle, subprocess
p = 'test/qrun/p%s' % sys.argv[1]; k = pickle.load(open(p + '/cells.pkl', 'rb')); xs = [c[0] * 16 for c in k]; ys = [c[1] * 16 for c in k]
print('x %d..%d y %d..%d' % (min(xs), max(xs), min(ys), max(ys)))
subprocess.run([sys.executable, 'test/stagemap.py', p, str(min(xs) - 60), str(max(xs) + 80), str(min(ys) - 50), str(max(ys) + 60), sys.argv[2]] + sys.argv[3:4])
