"""Explores a side-scrolling stage of GQ2 on QuickNES with God mode rules on, keeping for every place the buttons
that reach it from START.st.  python3 test/stage.py START.st OUTDIR [seconds] [seed] [X Y ...]   (places to aim for, one after another)
Place = the way moved since START, added up from $32 (across) and $34 (down), in 16-pixel steps. One core, no window.
Writes OUTDIR/best.txt (buttons to the place furthest right), goal*.txt/.png when the stage is left, sheet.png."""
import sys, os, random, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game
from PIL import Image

def low(g): return g.r(0x32), g.r(0x34)
def follow(p, a, b):   # map position p carried on from the low bytes a to b (screens are 256 x 240)
    return p[0] + (b[0] - a[0] + 128) % 256 - 128, p[1] + (b[1] - a[1] + 120) % 240 - 120
def gone(g, H):   # the status bar is missing for 40 frames, not for a flicker
    if abs(hud(g) - H) <= 60: return False
    st = g.save(); r = True
    for _ in range(8):
        g.step(5); r = r and abs(hud(g) - H) > 60
    g.load(st); return r
def hud(g): return int((g.rows()[197:206, 20:150] != 0).sum())
MOVES = [('right', 24), ('right+a', 24), ('right+a', 12), ('left', 24), ('left+a', 24), ('a', 20), ('', 12), ('right+b', 10), ('down', 16), ('left+a', 12), ('up', 16), ('b', 8)]

if os.environ.get('GOLEFT'): MOVES = [(k.replace('right', 'L').replace('left', 'right').replace('L', 'left'), n) for k, n in MOVES]   # the way back through a stage
if os.environ.get('MIRRORS'): MOVES = [m for m in MOVES if m[0] != 'up']   # rooms with doors: up would go through; a goal place (!) must be stood on
if os.environ.get('NODARK'): MOVES += [('right+a+b', 6), ('right+a+b', 14), ('left+a+b', 6)]   # walls to shoot through
AHEAD, BACK = ('left', 'right') if os.environ.get('GOLEFT') else ('right', 'left')

def pick():   # one move, or the game's basic one: jump, let go, press again to hover
    if os.environ.get('TORNADO') and random.random() < .35:   # weapon Tornado as a step: shoot in the air, land on it, jump again
        d = random.choice([AHEAD, BACK]); e = random.choice([d, d, ''])
        return [(d + '+a', random.randint(6, 40)), (d + '+a+b', random.randint(3, 8)), (e, random.randint(2, 30)), ((e + '+a').strip('+'), random.randint(20, 60)), (random.choice([d, '']), random.randint(4, 30))]
    if random.random() < .6: return [random.choice(MOVES)]
    d = random.choice([AHEAD, AHEAD, BACK])
    return [(d + '+a', random.randint(8, 30)), (d, 2), (d + '+a', random.randint(8, 90)), (random.choice([d, '']), random.randint(4, 40))]

def cost(k, aim): return ((k[0] * 16 - aim[0]) ** 2 + (0 if aim[1] is None else k[1] * 16 - aim[1]) ** 2) ** .5 / 24 if aim else 0
def dy(p, aim): return 0 if aim[1] is None else abs(p[1] - aim[1])   # * = any height

def main():
    start, out = open(sys.argv[1], 'rb').read(), sys.argv[2]; os.system('rm -f %s/goal*' % out)
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 60; random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    v = sys.argv[5:]; aims = [(int(x), None if '*' in y else int(y.rstrip('~!')), '~' in y or '*' in y, '!' in y) for x, y in zip(v[::2], v[1::2])]; aim = aims.pop(0) if aims else None
    os.makedirs(out, exist_ok=True)
    g = new_game(); g.step(2); g.load(start)
    def key(p): return p[0] >> 4, p[1] >> 4
    g.step(1); g.load(start); p0 = low(g)
    H = hud(g); cells = {key(p0): [g.save(), None, None, 0, p0]}   # state, parent, moves, visits, position
    order = list(cells); t0 = time.time(); goals = 0; tries = 0; way = None
    def chain(k, extra=()):
        r = list(extra)
        while cells[k][1] is not None: r = list(cells[k][2]) + r; k = cells[k][1]
        return r
    while time.time() - t0 < T and goals < 1:
        c = [random.choice(order) if random.random() < .5 else order[-1 - int(random.random() ** 2 * min(60, len(order)))] for _ in range(8 if aim else 4)]
        k0 = min(c, key=lambda k: cells[k][3] + cost(k, aim))
        if way and random.random() < .4: k0 = way
        cell = cells[k0]; cell[3] += 1; tries += 1
        g.load(cell[0]); p = cell[4]; q = low(g); parent = k0; since = []
        for keys, n in [m for _ in range(5) for m in pick()]:
            pb = p; g.hold(keys); since.append((keys, n)); bad = False
            for _ in range(n):
                if g.r(0x38) and 1 <= g.r(0x36) <= 8: g.w(0x38, g.r(0x36))
                g.step()
                n = low(g); p = follow(p, q, n); q = n
                if g.r(0x30) == 6: bad = True; break
            if bad: break
            if g.r(0x30) == 7 or gone(g, H):   # 7 = won
                if g.r(0x30) != 7 and (pb[0] > p0[0] - 60 if AHEAD == 'left' else pb[0] < p0[0] + 60) and not os.environ.get('ANYEXIT'): bad = True; break   # out by the way he came in
                if os.environ.get('NODARK') and g.r(0x30) != 7: bad = True; break   # a killed lantern carrier darkens the room: no way out, only trouble
                goals += 1; g.shot('%s/goal%d.png' % (out, goals))
                pickle.dump(chain(parent, since), open('%s/goal%d.pkl' % (out, goals), 'wb')); open('%s/goal%d.st' % (out, goals), 'wb').write(g.save())
                print('left the stage from', p, flush=True); break
            
            k = key(p)
            if k not in cells: cells[k] = [g.save(), parent, list(since), 0, p]; order.append(k); parent = k; since = []
            if aim and aim[3] and abs(p[0] - aim[0]) < 32 and dy(p, aim) < 32 and (not os.environ.get('MIRRORS') or g.r(0x30) == 0 and abs(p[0] - aim[0]) < 12):   # a waypoint marked ! is the goal
                goals += 1; g.shot(out + '/goal1.png'); pickle.dump(chain(k), open(out + '/goal1.pkl', 'wb')); print('goal place', p, 'after %d s' % (time.time() - t0)); break
            if aim and aims and abs(p[0] - aim[0]) < 24 and dy(p, aim) < 24 and (aim[2] or g.r(0x30) in (0, 3)):   # standing or clinging
                print('at', p, 'after %d s' % (time.time() - t0), flush=True); aim = aims.pop(0)
                way = k
    print(tries, 'tries', len(cells), 'places; x', min(k[0] for k in cells) * 16, '..', max(k[0] for k in cells) * 16, 'y', min(k[1] for k in cells) * 16, '..', max(k[1] for k in cells) * 16)
    ks = sorted(cells); far = max(ks); g.load(cells[far][0]); open(out + '/far.st', 'wb').write(g.save())
    pickle.dump(chain(far), open(out + '/far.pkl', 'wb'))
    pickle.dump({k: (c[1], c[2]) for k, c in cells.items()}, open(out + '/chains.pkl', 'wb'))   # parent, moves
    pickle.dump({k: (c[0], c[4]) for k, c in cells.items()}, open(out + '/cells.pkl', 'wb'))
    for y in range(min(k[1] for k in cells), max(k[1] for k in cells) + 1):
        print('%5d ' % (y * 16) + ''.join('#' if (x, y) in cells else '.' for x in range(min(k[0] for k in cells), max(k[0] for k in cells) + 1)))
    im = []
    for i in range(24):
        k = ks[i * (len(ks) - 1) // 23]; g.load(cells[k][0]); g.step(1); g.shot(out + '/t.png'); im.append(Image.open(out + '/t.png').convert('RGB').copy())
    w, h = im[0].size; S = Image.new('RGB', (6 * w, 4 * h))
    for i, p in enumerate(im): S.paste(p, (i % 6 * w, i // 6 * h))
    S.save(out + '/sheet.png')
if __name__ == '__main__': main()
