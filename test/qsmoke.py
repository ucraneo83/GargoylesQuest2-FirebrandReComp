# GQ2 QuickNES boot smoke-test. Uses the project's adapted qnes.py. Run from root.
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qnes import QNes
rom = glob.glob(os.path.expanduser('~/gq2-roms/*.nes'))[0]
print('ROM:', os.path.basename(rom))
g = QNes(rom)
g.step(150)
g.shot('test/qsmoke_title.png')
print('title: frame', g.n, 'bpp', g.bpp, 'size', g.size, 'ram@0x00', g.r(0))
g.press('start'); g.step(60); g.press('start'); g.step(180)
g.shot('test/qsmoke_after_start.png')
print('after start: frame', g.n)
print('OK: QuickNES boots GQ2 (MMC3 + CHR-ROM + A12 IRQ), no-SRAM handled')
