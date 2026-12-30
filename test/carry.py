"""Carries the QuickNES journey over to the recomp, piece by piece: carry.py RC_PIECE FIRST LAST [seconds a piece]
RC_PIECE = piece of the recomp's journey that stands where QuickNES piece FIRST stands. Saves test/journey_rc/NN under the
QuickNES numbers, so it can be stopped and carried on:  carry.py 40 40 176.
Stages and fights go through follow.py. Towns, palaces and the world map are walked here step by step: when somebody stands in
the way he waits and tries again; when he ends up elsewhere he walks back to the place the route has. LONG RUN (300 frames/s).
DRY=n plays on QuickNES instead, n idle frames late, to try this tool itself (seconds)."""
import sys, os, pickle, subprocess, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('DRY'); os.environ['GQ2_CORE'] = 'qn'
import journey, walk
from PIL import Image
Q = journey.D; OUT = '/tmp/gq2dry' if DRY else Q + '_rc'; os.makedirs(OUT, exist_ok=True); random.seed(1)
OPP = dict(left='right', right='left', up='down', down='up')
def core(rc): os.environ['GQ2_CORE'] = 'recomp' if rc and not DRY else 'qn'; journey.D = OUT if rc else Q
def load(n, rc): core(rc); return journey.Journey(n)
def log(n): return pickle.load(open(Q + '/%02d.pkl' % n, 'rb'))
def at(g): return g.r16(0xAA), g.r(0xAC) + 240 * g.r(0xAD)
def ref(a, moves):   # place and kind of screen after every move
    j = load(a, 0); r = [(at(j.g), walk.in_stage(j.g))]
    for k, n in moves: j.do(k, n); r.append((at(j.g), walk.in_stage(j.g)))
    return r
def back(R, want):   # a few steps to the wanted place, when he is close
    for _ in range(60):
        p = at(R.g); dx, dy = want[0] - p[0], want[1] - p[1]
        if (dx, dy) == (0, 0): return True
        if abs(dx) + abs(dy) > 160: return False
        c = [k for k, d in (('right', dx > 0), ('left', dx < 0), ('down', dy > 0), ('up', dy < 0)) if d]
        R.do(random.choice(c), 8); R.do('', 4)
        if at(R.g) == p: R.do(random.choice(['left', 'right', 'up', 'down']), 8) if random.random() < .3 else R.do('', 16)
    return at(R.g) == want
def free(g):   # can he take a step? if not, a talk or a menu is still open
    s = g.save(); p = at(g); r = False
    for k in OPP: g.load(s); g.hold(k); g.step(10); g.hold(); g.step(4); r = r or at(g) != p
    g.load(s); g.step(1); g.load(s); return r
def top(R, moves, r):
    waits = 0
    for i, (k, n) in enumerate(moves):
        if r[i][1] or walk.in_stage(R.g) or k not in OPP: R.do(k, n); continue
        p = at(R.g); want = r[i + 1][0]
        R.do(k, n)
        if i + 1 < len(moves) and moves[i + 1][0] == '': nxt = r[min(i + 2, len(moves))][0]
        else: nxt = want
        for t in range(40):   # not moved although the route did: somebody is in the way
            if at(R.g) != p or r[i][0] == nxt: break
            R.do('', 12); R.do(k, n); waits += 1
        if walk.dark(R.g): continue
        g = R.g; s = g.save(); g.hold(''); g.step(4); q = at(g); g.load(s)
        if q != nxt and abs(q[0] - nxt[0]) + abs(q[1] - nxt[1]) <= 160 and not back(R, nxt): return waits, 'lost at move %d: at %s, wanted %s' % (i, at(R.g), nxt)
    return waits, ''
def end_of(n, rc, f):
    g = load(n, rc).g; g.step(2); g.shot(f); return at(g), walk.in_stage(g), (g.r(0x28), g.r(0x29))
def parts(a, moves):   # cuts a piece where a stage or fight begins or ends (top-down and stage need different tools); a dark screen decides nothing
    j = load(a, 0); g = j.g; g.step(2); f = walk.in_stage(g); g = load(a, 0).g; j.g = g; out = [[f, 0]]; since = 0
    for i, (k, n) in enumerate(moves):
        j.do(k, n); since += n
        v = out[-1][0] if walk.dark(g) else walk.in_stage(g)
        if v != out[-1][0] and since > 90 and i + 1 < len(moves):
            out.append([v, i + 1]); since = 0; f = Q + '/%d' % (900 + len(out)); pickle.dump(j.log, open(f + '.pkl', 'wb')); open(f + '.st', 'wb').write(g.save())
    e = [x[1] for x in out[1:]] + [len(moves)]
    return [(v, a if m == 0 else 901 + m, moves[i:e[m]]) for m, (v, i) in enumerate(out)]
def settle(n, want):   # waits until the recomp shows the kind of screen the route has next
    R = load(n, 1); core(1); g = R.g; g.step(2); g = load(n, 1).g; R.g = g; w = 0
    while (walk.dark(g) or walk.in_stage(g) != want) and w < 900: R.do('', 10); w += 10
    if w: R.save(n)
    return w < 900
def piece(a, b, src, first, delay, seed):   # one piece; returns what went wrong
    moves = log(b)[len(log(a)):]; t0 = time.time(); why = ''; waits = 0; P = parts(a, moves)
    for m, (stage, ra, mv) in enumerate(P):
        to = b if m == len(P) - 1 else 951 + m; f0 = not m
        if stage:
            f = '/tmp/gq2chain%s.pkl' % (DRY or ''); pickle.dump(mv, open(f, 'wb')); env = dict(os.environ)
            if DRY:
                env.update(FOLLOW_CORE='qn', FOLLOW_DIR=OUT); R = load(src, not first or m); R.do('', int(DRY)); core(1); R.save(950); src = 950
            t = subprocess.run([sys.executable, 'test/follow.py', str(src), f, str(ra), str(to), T, str(seed)], capture_output=True, text=True, env=env); t, e = t.stdout, t.stderr
            if '\nreached' not in t:
                print('\n'.join(l for l in t.splitlines() if l and not l.startswith(('HR_', 'served')))[-900:] + e[-600:] * ('Traceback' in e), flush=True); why = 'route not carried over (best kept as piece 90)'; break
        else:
            r = ref(ra, mv); wants = free(load(b, 0).g) if to == b else False   # first: in a dry run a new machine ends the old one
            R = load(src, not (DRY and first and f0)); core(1); R.do('', 1 + (delay if f0 else 0))
            w, why = top(R, mv, r); waits += w
            if not why and not walk.in_stage(R.g) and wants:   # text ran a little later here: read on until he can walk
                for _ in range(40):
                    if free(R.g): break
                    R.do('a', 6); R.do('', 60); waits += 1
                else: why = 'cannot walk at the end'
            R.save(to)
            if why: break
        if to != b and not settle(to, P[m + 1][0]): why = 'part %d of %d: the next screen does not come' % (m + 1, len(P)); break
        src = to
    if not why:
        X = end_of(b, 1, '/tmp/gq2a.png'); Y = end_of(b, 0, '/tmp/gq2b.png')
        o = Image.new('RGB', (512, 240)); o.paste(Image.open('/tmp/gq2a.png').convert('RGB'), (0, 0)); o.paste(Image.open('/tmp/gq2b.png').convert('RGB'), (256, 0)); o.save(OUT + '/pair%03d.png' % b)
        if X[1:] != Y[1:] or not Y[1] and X[0] != Y[0]: why = 'other place: %s, wanted %s' % (X, Y)
    print('%d -> %d %s, delay %d, waited %d times, %d s: %s' % (a, b, '+'.join('stage' if x[0] else 'top' for x in P), delay, waits, time.time() - t0, why or 'ok'), flush=True)
    return why
if __name__ == '__main__':
    rc, first, last = map(int, sys.argv[1:4]); T = sys.argv[4] if len(sys.argv) > 4 else '600'; end = log(last)
    way = [n for n in range(first, last + 1) if os.path.exists(Q + '/%02d.pkl' % n) and log(n) == end[:len(log(n))]]
    i = 0; fails = {}   # a missed press shows only in the next piece: then the one before is played again with another delay
    while i < len(way) - 1:
        a, b = way[i], way[i + 1]; n = fails.get(i, 0)
        if not piece(a, b, rc if i == 0 else a, i == 0, (int(DRY) if DRY and i == 0 else 0) + n * 11, n + 1): i += 1; continue
        fails[i] = n + 1
        if n + 1 > 5: sys.exit('STOPPED at %d -> %d' % (a, b))
        if n % 2 and i: i -= 1; fails[i] = fails.get(i, 0) + 1
    print('all pieces carried over to', last)
