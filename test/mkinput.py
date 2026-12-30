# Generate a nesrecomp --input file that drives BOTH the recomp host (nes_game --input)
# and QuickNES (test/play_qnes.py) with one identical frame schedule - proper oracle
# discipline. Mirrors the timing proven in test/pw.py. Tokens are UPPERCASE (recomp format);
# play_qnes.py maps them to QuickNES. Both are NTSC NES, so the same absolute-frame schedule
# applies to each.
import sys

class Emit:
    def __init__(s):
        s.f = 1
        s.out = ['1\t-']
    def wait(s, n):
        s.f += n
    def press(s, b, hold=6, after=3):
        s.out.append('%d\t%s' % (s.f, b)); s.f += hold
        s.out.append('%d\t-' % s.f); s.f += after
    def tap(s, b, n=1):
        for _ in range(n):
            s.press(b, 2, 3)
    def text(s):
        return '\n'.join(s.out) + '\n'

def password_segment(e, pw):
    e.wait(439)                         # title becomes interactive ~frame 420
    e.press('START', 6); e.wait(60)
    e.press('DOWN', 4); e.wait(25)      # menu START / PASSWORD -> PASSWORD
    e.press('A', 6); e.wait(50)         # open the 15-digit box (all 0)
    pw = pw.replace('-', '').replace(' ', '')
    for i, ch in enumerate(pw):
        e.tap('UP', int(ch))            # 0->digit
        if i < len(pw) - 1:
            e.tap('RIGHT')
    e.press('A', 6); e.wait(120)        # confirm -> load game

if __name__ == '__main__':
    pw = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else 'test/gen.input'
    hold_after = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    e = Emit()
    password_segment(e, pw)
    if hold_after:
        e.wait(hold_after)
    hdr = '# GQ2 generated input: password %s. Drives recomp host (--input) + QuickNES (play_qnes.py).\n' % pw
    open(out, 'w').write(hdr + e.text())
    print('wrote', out, 'final frame', e.f)
