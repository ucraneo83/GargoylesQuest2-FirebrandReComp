# Replay a nesrecomp --input file through QuickNES (the NES test core),
# screenshotting periodically. The QuickNES side of the GQ2 pixel oracle (mirrors
# oracle_nes.lua for Mesen). Usage:
#   python3 test/play_qnes.py [input=test/advance.input] [end_frame] [shot_every] [outdir=test/qrun]
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qnes import QNes

MAP = {'A':'a','B':'b','UP':'up','DOWN':'down','LEFT':'left','RIGHT':'right','SELECT':'select','START':'start'}

def parse(path):
    steps = []
    for ln in open(path):
        ln = ln.split('#')[0].strip()
        if not ln:
            continue
        p = ln.split(None, 1)
        fr = int(p[0]); btn = p[1].strip() if len(p) > 1 else '-'
        keys = '' if btn == '-' else '+'.join(MAP[t] for t in btn.replace('+', ' ').split())
        steps.append((fr, keys))
    return steps

def main():
    inp = sys.argv[1] if len(sys.argv) > 1 else 'test/advance.input'
    end = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    every = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    outdir = sys.argv[4] if len(sys.argv) > 4 else 'test/qrun'
    os.makedirs(outdir, exist_ok=True)
    rom = glob.glob(os.path.expanduser('~/gq2-roms/*.nes'))[0]
    g = QNes(rom)
    steps = parse(inp); si = 0
    last = end or (steps[-1][0] + 120)
    while g.n < last:
        while si < len(steps) and steps[si][0] <= g.n:
            g.hold(steps[si][1]); si += 1
        g.step()
        if every and g.n % every == 0:
            g.shot('%s/q%05d.png' % (outdir, g.n))
    g.shot('%s/q%05d.png' % (outdir, g.n))
    print('done: frame', g.n, 'steps', len(steps), 'shots in', outdir)

main()
