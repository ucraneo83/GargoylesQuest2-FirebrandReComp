"""An arena stage: random fighting until the stage is won ($30 = 7) or left. arena.py PIECE OUT.pkl [seconds]
Enemy life: $0418-$041F, one byte each. Prints how many had been beaten."""
import sys, os, random, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import Journey
import stage
g = Journey(int(sys.argv[1])).g; b = g.save(); T = float(sys.argv[3]) if len(sys.argv) > 3 else 90; t0 = time.time(); H = None; seed = 0; most = 0
g.step(1); H = stage.hud(g); g.load(b)
while time.time() - t0 < T:
    seed += 1; random.seed(seed); g.load(b); log = []; kills = 0; n = 0; prev = list(g.ram[0x418:0x420])
    while n < 9000:
        k = random.choice(['right+b', 'left+b', 'b', 'b', 'right', 'left', 'a+b', 'right+a', 'left+a', 'right+a']); d = random.choice([4, 8, 12, 20]); g.hold(k); log.append((k, d)); n += d
        for _ in range(d):
            if g.r(0x38): g.w(0x38, g.r(0x36))
            g.step(); c = list(g.ram[0x418:0x420]); kills += sum(p > 0 and q == 0 for p, q in zip(prev, c)); prev = c
            if g.r(0x30) in (6, 7): break
        if g.r(0x30) == 6: break
        if g.r(0x30) == 7 or stage.gone(g, H):
            pickle.dump(log, open(sys.argv[2], 'wb')); g.shot(sys.argv[2][:-4] + '.png'); print('ended after %d frames, %d beaten, state %d, play %d' % (n, kills, g.r(0x30), seed)); sys.exit()
    if kills > most: most = kills; print('play', seed, 'beaten', kills, 'in', n, flush=True)
print('no end found; most beaten', most)
