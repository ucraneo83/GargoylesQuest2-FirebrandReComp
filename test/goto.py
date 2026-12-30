"""Shortest walk on a top-down map to a place: goto.py PIECE SCREENS(hex,comma) TARGET_SCREEN X Y [tolerance]
Prints the way. SCREENS = the screens he may walk on (keeps him out of towns). X, Y = $32, $34."""
import sys, os
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
import walk
D = dict(u='up', d='down', l='left', r='right')
def go(g, ok, scr, x, y, tol=10, limit=60000):
    g.step(1); seen = {walk.place(g)}; q = deque([(g.save(), '')]); best = (9999, '')
    while q and limit:
        s, path = q.popleft()
        for c in 'udlr':
            limit -= 1; g.load(s); g.hold(D[c]); g.step(8); g.hold(); g.step(4)
            k = walk.place(g)
            if g.r(0x2D) not in ok or k in seen or walk.dark(g): continue
            seen.add(k); q.append((g.save(), path + c))
            if g.r(0x2D) == scr or g.r(0x2B) == scr:
                d = abs(g.r(0x32) - x) + abs(g.r(0x34) - y)
                if d < best[0]: best = (d, path + c, g.r(0x32), g.r(0x34), hex(g.r(0x2D)))
                if d <= tol: return best
    return best
if __name__ == '__main__':
    a = sys.argv; g = Journey(int(a[1])).g
    print(go(g, {int(v, 16) for v in a[2].split(',')}, int(a[3], 16), int(a[4]), int(a[5]), int(a[6]) if len(a) > 6 else 10))
