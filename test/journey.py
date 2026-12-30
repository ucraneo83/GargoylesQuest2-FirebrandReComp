"""One button record from power-on, piece by piece, God mode rules on. test/journey/NN.pkl = all (buttons, frames) so far,
NN.st = QuickNES state there, NN.png = picture. Pieces are written by hand or found by stage.py / walk.py.
  python3 test/journey.py start        piece 01: power-on to the training stage
  python3 test/journey.py input NN     writes test/journey_NN.input for the recompiled game (run it with --god-mode)"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game
from walk import dark
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'journey_rc' if os.environ.get('GQ2_CORE') == 'recomp' else 'journey')
DIR = dict(u='up', d='down', l='left', r='right')
TO_TRAINING = 'ddddddddddddddddddddddddudddddddrrrrrrrrrrdddddrrrdddrddlllllluuuuuurrruurrrrrrrrrrrrrrrrrrrrrru'

class Journey:
    def __init__(s, n=None):
        s.g = new_game(); s.log = []
        if n is not None:
            s.g.step(2); s.log = pickle.load(open(D + '/%02d.pkl' % n, 'rb')); s.g.load(open(D + '/%02d.st' % n, 'rb').read())
    def do(s, keys, n):
        s.log.append((keys, n)); g = s.g; g.hold(keys)
        if hasattr(g, 'L') and hasattr(g.L, 'gq2_step'): return g.step(n, god=1)
        for _ in range(n):
            if g.r(0x38) and 1 <= g.r(0x36) <= 8: g.w(0x38, g.r(0x36))
            g.step()
    def walk(s, path):
        for c in path:
            a = s.g.r(0x2D); s.do(DIR[c], 8); s.do('', 4)
            for _ in range(60):
                if not dark(s.g): break
                s.do('', 10)
            if abs((s.g.r(0x2D) & 15) - (a & 15)) > 1: s.do('', 120)
    def talk(s, n):
        for _ in range(n): s.do('a', 6); s.do('', 60)
        for _ in range(2): s.do('b', 6); s.do('', 40)
    def chain(s, f):
        for k, n in pickle.load(open(f, 'rb')): s.do(k, n)
    def save(s, n):
        s.do('', 1); os.makedirs(D, exist_ok=True); f = D + '/%02d' % n
        pickle.dump(s.log, open(f + '.pkl', 'wb')); open(f + '.st', 'wb').write(s.g.save()); s.g.shot(f + '.png')
        print('piece %02d: %d frames from power-on, life %d/%d lives %d' % (n, sum(x[1] for x in s.log), s.g.r(0x38), s.g.r(0x36), s.g.r(0x39)))

if __name__ == '__main__':
    if sys.argv[1] == 'input':
        n = int(sys.argv[2]); f = 0; out = ['# written by test/journey.py; run with --god-mode']
        for k, c in pickle.load(open(D + '/%02d.pkl' % n, 'rb')): out.append('%d %s' % (f, k.upper() or '-')); f += c
        open(D + '_%02d.input' % n, 'w').write('\n'.join(out) + '\n'); print(f, 'frames')
    elif sys.argv[1] == 'start':
        j = Journey(); j.do('', 440); f = 440
        while f < 2100: j.do('start' if (f // 20) % 2 == 0 else 'a', 8); j.do('', 12); f += 20
        j.do('', 60)
        for _ in range(2): j.do('b', 6); j.do('', 40)
        j.walk(TO_TRAINING); j.do('', 200); j.save(1)
