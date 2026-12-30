# Where does each password resume, and what does it set in RAM? One contact sheet + RAM diff.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pw import new_game, to_password_screen, enter
from PIL import Image
P = [('gibea0','00400041-6021002'),('gibea','40400061-6022003'),('gibea_alt','00400051-6021003'),
     ('hecate','40404061-7152017'),('barr','40504061-7202117'),('sidon','40504072-7202117'),
     ('topete','54685223-8374428'),('topete_alt','58685634-8304438'),('soulstream','55645604-8344438'),
     ('essence','51645273-8334428'),('kingcurse','51615153-8303428'),('lethe','69798955-9465549'),
     ('final','69797945-9505559'),('INVALID','12345678-1234567')]
os.makedirs('test/pwmap', exist_ok=True)
ram, ims = {}, []
for n, c in P:
    g = new_game(); to_password_screen(g); enter(g, c)
    g.press('a', hold=6); g.step(240)
    f = 'test/pwmap/%s.png' % n
    g.shot(f); ims.append(Image.open(f).convert('RGB')); ram[n] = bytes(g.ram[:0x800])
W = 5
s = Image.new('RGB', (256*W, 240*((len(ims)+W-1)//W)))
for i, m in enumerate(ims): s.paste(m, (256*(i%W), 240*(i//W)))
s.save('test/pwmap_sheet.png')
base = ram['gibea0']
for n, c in P:
    d = [a for a in range(0x800) if ram[n][a] != base[a] and not 0x100 <= a < 0x300]
    print('%-11s %s diff=%3d' % (n, c, len(d)), ' '.join('%03X:%02X>%02X' % (a, base[a], ram[n][a]) for a in d[:22]))
