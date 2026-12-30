"""Follows a route found on QuickNES on the recompiled game's own engine, searching only where it no longer fits.
  python3 test/follow.py FROM_PIECE REF_CHAIN.pkl REF_PIECE NEW_PIECE [seconds] [seed] [from move]
FROM/NEW are pieces of the recomp's journey (journey_rc), REF_PIECE the QuickNES piece where REF_CHAIN starts.
Fights that end when all enemies are dead (state 8; $124 = enemies left) are searched for kills, not for places.
FOLLOW_CORE=qn tries it on QuickNES instead, pieces in FOLLOW_DIR (fast; for testing this tool).
Ends when the reference route ends (or he wins, $30 = 7). LONG RUN: about 300 frames a second."""
import sys, os, random, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['GQ2_CORE'] = 'qn'
import journey, stage
QD = journey.D
low, step_to = stage.low, stage.follow
fr, chain, refp, new = int(sys.argv[1]), pickle.load(open(sys.argv[2], 'rb')), int(sys.argv[3]), int(sys.argv[4]); T = float(sys.argv[5]) if len(sys.argv) > 5 else 300
def room(g): return g.r(0x28), g.r(0x29)   # changes only when another room is loaded
def adv(p, q, g, c):   # (across, down, room, frames in it); counted afresh from every door, whose two sides can have the same low bytes
    a = low(g); m = room(g)
    if m != p[2]: return a + (m, 0)
    return (a if p[3] < 60 else step_to(p, q, a)) + (m, p[3] + c)
LIFE = [0x124] + list(range(0x418, 0x420))   # enemies left to kill; life of the enemies, a boss has one of these
def begin(g): return low(g) + (room(g), 99)
# the reference: position and state after every move, moves cut to at most 24 frames
ref = []; j = journey.Journey(refp); g = j.g; p = begin(g); q = low(g); mv = []
for k, n in chain:
    while n > 0: mv.append((k, min(n, 24))); n -= 24
for k, n in mv:
    for _ in range(n): j.do(k, 1); p = adv(p, q, g, 1); q = low(g)
    ref.append((p, g.r(0x30), [g.r(x) for x in LIFE]))
print(len(mv), 'moves,', sum(n for _, n in mv), 'frames in the reference; ends in state', ref[-1][1], flush=True)
E = next((i for i, x in enumerate(ref) if x[1] in (7, 8)), None); F = V = None   # a fight: from move F to E, V = the value that goes down to 0
if E is not None:
    G = E
    while G and ref[G - 1][0][2] == ref[E][0][2]: G -= 1
    c = []
    for v in range(len(LIFE)):
        a = [ref[i][2][v] for i in range(G, E + 1)]
        while a and a[-1] == 0: a.pop()   # the hit that ended it may lie a little before the state
        n = E + 1 - G - len(a); m = len(a)
        while m and a[m - 1] and (m == len(a) or a[m - 1] >= a[m]): m -= 1
        if a and (n or v) and (v or max(a) > a[-1]): c.append((v == 0, max(a[m:]), v, G + m))
    if c: _, top, V, F = max(c); print('fight: moves', F, 'to', E, 'life at %03X' % LIFE[V], 'from', top)
    else: print('a win without a life that goes down')
os.environ['GQ2_CORE'] = os.environ.get('FOLLOW_CORE', 'recomp'); journey.D = os.environ.get('FOLLOW_DIR', QD + '_rc')
R = journey.Journey(fr); g = R.g; random.seed(int(sys.argv[6]) if len(sys.argv) > 6 else 1); I0 = int(sys.argv[7]) if len(sys.argv) > 7 else 0
DIE = 6
def step(c):   # God mode rules on; stops at a win
    if hasattr(g, 'L') and hasattr(g.L, 'gq2_step'): return g.step(c, god=1, stop=7)
    for _ in range(c):
        if g.r(0x38) and 1 <= g.r(0x36) <= 8: g.w(0x38, g.r(0x36))
        g.step()
        if g.r(0x30) == 7: return
def run(moves, p):   # from the current state; yields after every move
    q = low(g)
    for k, n in moves:
        g.hold(k); d = 0
        while d < n:   # short bits, so that the low bytes cannot wrap unseen
            c = min(8, n - d); step(c); d += c; p = adv(p, q, g, c); q = low(g)
            if g.r(0x30) in (7, DIE): break
        yield (k, d), p, g.r(0x30)
        if g.r(0x30) in (7, DIE): return
def life(): return g.r(LIFE[V])
def explore(st, p, aim, goal, until, own, tick=0):   # keeps one state for every place reached and goes on from there, towards aim; own() = moves to try at a place; tick: tells moments apart too
    cells = {0: [st, p, [], 0]}; b = 5 if tick else 4
    while time.time() - t0 < T and g.n < until:
        c = min(random.sample(list(cells.values()), min(6, len(cells))), key=lambda c: c[3] + (abs(c[1][0] - aim[0]) + abs(c[1][1] - aim[1])) / 24); c[3] += 1
        g.load(c[0]); h = []
        for m, q, s in run(own(c[1]), c[1]):
            h.append(m)
            if s == DIE: break
            if goal(q, s): return g.save(), q, c[2] + h
            if s not in (5, 7, 8): 
                t = tick and sum(x[1] for x in c[2] + h) // tick; key = (q[0] >> b, q[1] >> b, q[2], t)
                if key not in cells: cells[key] = [g.save(), q, c[2] + h, t * .7]   # sooner is better
SHOTS = ['left+b', 'right+b', 'b', 'a+b', 'left', 'right', 'left+a+b', 'right+a+b', 'left+a', 'right+a', '']
def shoot(q):   # mostly: get level with the enemy (place: life address - $F0 across, - $B4 down) and shoot towards it
    if V and random.random() < .75:
        v = LIFE[V]; x = (g.r(v - 0xF0) - g.r(0x32) + 128) % 256 - 128; y = (g.r(v - 0xB4) - g.r(0x34) + 120) % 240 - 120
        d, o = ('right', 'left') if x > 0 else ('left', 'right'); r = []
        if abs(x) < 24: r.append((o, random.choice([8, 16, 24])))
        if y < -12: r.append((random.choice(['', d, o]) + '+a', random.randint(6, 30)))
        for _ in range(3): r += [(d, 2), (d + '+b' + random.choice(['', '+a']), random.choice([4, 6])), (random.choice(['', 'a', '']), random.choice([4, 8, 14]))]
        return [(k.strip('+'), n) for k, n in r]
    return [m for _ in range(3) for m in (stage.pick() if random.random() < .4 else [(random.choice(SHOTS), random.choice([4, 8, 12, 24]))])]
def fight(st, p):   # until dead: explores around the place where the reference made its next hit; returns moves and place, or None
    g.load(st); left = life(); way = []; s = g.r(0x30); n0 = g.n
    while left and s not in (7, 8):
        k = next((i for i in range(F, E + 1) if ref[i][2][V] < left), E); aim = ref[max(F, k - 1)][0]
        hit = explore(st, p, aim, lambda q, s: life() < left or s in (7, 8), 1e18, shoot, int(os.environ.get('TICK', 60)))
        if not hit: print('fight not won, life left', left); return None
        st, p, h = hit; way += h; g.load(st); left = life(); s = g.r(0x30)
        if os.environ.get('HITS'): print('  life', left, 'after', sum(x[1] for x in h), 'frames, searched', g.n - n0); n0 = g.n
    print('life 0 after %d s' % (time.time() - t0), flush=True)
    if s in (7, 8): return way, p
    for m, p, s in run([('', 8)] * 80, p):
        way.append(m)
        if s in (7, 8): return way, p
    return None
def ahead(st, p, i):   # a way to any place the reference has after move i
    a = ref[min(end - 1, i + 6)][0]; w = range(i + 1, min(end, i + 40))
    def own(q):
        if random.random() < .3: n = min(range(max(0, i - 10), min(end, i + 30)), key=lambda x: abs(ref[x][0][0] - q[0]) + abs(ref[x][0][1] - q[1])); return mv[n + 1:n + 6] or [('', 8)]
        return [m for _ in range(3) for m in stage.pick()]
    r = explore(st, p, a, lambda q, s: s not in (5, 7, 8) and any(near(q, s, x) for x in w), g.n + 12000, own)
    if r: g.load(r[0]); s = g.r(0x30); return r[0], r[1], 1 + max(x for x in w if near(r[1], s, x)), r[2]
def near(p, s, i, r=12): return p[2] == ref[i][0][2] and abs(p[0] - ref[i][0][0]) <= r and abs(p[1] - ref[i][0][1]) <= r and ((s in (0, 3)) == (ref[i][1] in (0, 3)))
t0 = time.time(); stack = [(g.save(), begin(g), 0, [], 0)]
if I0:   # carry on: the place in the reference that fits his low bytes, close to move I0
    a = low(g); c = [i for i in range(max(0, I0 - 80), min(len(ref), I0 + 80)) if abs(step_to((0, 0), (ref[i][0][0] % 256, ref[i][0][1] % 240), a)[0]) <= 14 and abs(step_to((0, 0), (ref[i][0][0] % 256, ref[i][0][1] % 240), a)[1]) <= 14]
    i = min(c, key=lambda i: abs(i - I0)); d = step_to((0, 0), (ref[i][0][0] % 256, ref[i][0][1] % 240), a); stack = [(g.save(), (ref[i][0][0] + d[0], ref[i][0][1] + d[1], room(g), 99), i + 1, [], 0)]
    print('carrying on from move', i + 1, 'at', stack[0][1])
keep = stack[:]; floor = 1; best = 0; end = len(mv); won = None; frames0 = g.n
while time.time() - t0 < T and not won:
    st, p0, i, done, fails = stack[-1]
    if i >= end: won = stack; break
    if F is not None and F <= i <= E:
        w = fight(st, p0)
        if not w: break
        if g.r(0x30) == 7: stack.append((g.save(), w[1], end, w[0], 0)); won = stack; break
        w, p, n = w[0], w[1], next((x for x in range(E, end) if ref[x][1] != 8), end)   # the game holds for a moment, then he can move again
        for m, p, s in run([('', 8)] * 90, p):
            w.append(m)
            if s != 8: break
        stack.append((g.save(), p, n, w, 0)); best = n; keep = stack[:]; floor = len(stack)   # a won fight is not given up again
        continue
    got = None
    if fails == 0: tries = [mv[i:i + 8]]
    else: tries = [[('', random.randint(1, 40))] + mv[i:i + 8] if random.random() < .3 else [m for _ in range(4) for m in stage.pick()] for _ in range(6)]
    for t in tries:
        g.load(st); h = []
        for m, p, s in run(t, p0):
            h.append(m)
            if s == 7: got = (None, p, end, list(h)); break
            if s == DIE: break
            hit = [x for x in range(min(end, i + 40) - 1, i, -1) if near(p, s, x)]
            if hit and (not got or hit[0] > got[2]): got = (g.save(), p, hit[0] + 1 if hit[0] < end else end, list(h))
        if got and (got[2] >= min(end, i + 4)): break
    if not got and fails == 1: got = ahead(st, p0, i)
    if got and got[2] > i: 
        if got[0] is None: got = (g.save(),) + got[1:]
        stack.append((got[0], got[1], got[2], got[3], 0))
        if got[2] // 50 > best // 50: print('move', got[2], 'of', end, 'at', got[1], '%d s' % (time.time() - t0), flush=True)
        if got[2] > best: best = got[2]; keep = stack[:]
    else:
        fails += 1; stack[-1] = (st, p0, i, done, fails)
        if fails > 3 and len(stack) > floor:
            for _ in range(min(len(stack) - floor, random.choice([1, 1, 2, 4]))): stack.pop()
            a = stack[-1]; stack[-1] = a[:4] + (max(1, a[4]),)
print('reached' if won else 'NOT reached', best, 'of', end, '%d s, %d frames run' % (time.time() - t0, g.n - frames0))
if not won: print('kept: move', best)
final = [m for s in (stack if won else keep) for m in s[3]]
R = journey.Journey(fr)
for k, n in final: R.do(k, n)
print('replay ends at', low(R.g), 'state', R.g.r(0x30), '- route', low(g) if won else '')
R.save(new if won else 90 if fr != 90 else 91)
