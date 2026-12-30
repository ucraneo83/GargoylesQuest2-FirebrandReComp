# GQ2 password navigation on QuickNES. Reusable: reach the password screen from power-on,
# enter a 15-digit code (UP raises a digit, RIGHT advances, A confirms), load the game.
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qnes import QNes

def tap(g, k, n=1):
    for _ in range(n):
        g.press(k, hold=2, after=3)

def to_password_screen(g):
    g.step(440)                     # title becomes interactive ~frame 420
    g.press('start', hold=6); g.step(60)
    g.press('down', hold=4); g.step(25)     # menu: START / PASSWORD -> PASSWORD
    g.press('a', hold=6); g.step(50)        # open the 15-digit entry box (all 0)

def enter(g, pw):
    pw = pw.replace('-', '').replace(' ', '')
    for i, ch in enumerate(pw):
        tap(g, 'up', int(ch))
        if i < len(pw) - 1:
            tap(g, 'right')

def new_game():
    rom = glob.glob(os.path.expanduser('~/gq2-roms/*.nes'))[0]
    if os.environ.get('GQ2_CORE') == 'recomp':
        from rcore import RNes
        return RNes(rom)
    return QNes(rom)

if __name__ == '__main__':
    pw = sys.argv[1] if len(sys.argv) > 1 else '00400041-6021002'   # Gibea checkpoint
    g = new_game()
    to_password_screen(g)
    enter(g, pw)
    g.shot('test/pw_entered.png')           # read digits BEFORE confirm
    g.press('a', hold=6); g.step(90)        # confirm -> load game
    g.shot('test/pw_loaded.png')
    print('entered', pw, 'frame', g.n)
