"""Drives the real window, hidden (SDL dummy video and sound), over its debug server on 127.0.0.1.
  python3 test/window_check.py PROGRAM OUTDIR look     walks the menu with the controller, a picture at every step"""
import sys, os, json, socket, subprocess, time, glob, shutil
exe, out, what = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
class Window:
    def __init__(s, tag, *args, keep=False):
        s.dir = os.path.join(out, tag); 
        if not keep: shutil.rmtree(s.dir, ignore_errors=True)
        os.makedirs(s.dir, exist_ok=True); a = socket.socket(); a.bind(('127.0.0.1', 0)); port = a.getsockname()[1]; a.close()
        env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', NESRECOMP_NO_LAUNCHER='1')
        s.p = subprocess.Popen([exe, glob.glob(os.path.expanduser('~/gq2-roms/*.nes'))[0], '--config', s.dir + '/config.ini', '--tcp', str(port), '--hidden', '--no-save', *args],
                               cwd=s.dir, env=env, stdout=open(s.dir + '/log.txt', 'w'), stderr=subprocess.STDOUT)
        s.k = None; s.buf = b''; s.id = 0
        for _ in range(300):
            try: s.k = socket.create_connection(('127.0.0.1', port), timeout=20); break
            except OSError:
                if s.p.poll() is not None: raise SystemExit('the window ended: %s, see %s/log.txt' % (s.p.returncode, s.dir))
                time.sleep(.1)
    def cmd(s, name, **f):
        s.id += 1; s.k.sendall((json.dumps(dict(f, cmd=name, id=s.id)) + '\n').encode())
        while b'\n' not in s.buf: s.buf += s.k.recv(65536)
        l, s.buf = s.buf.split(b'\n', 1); return json.loads(l)
    def frame(s): return s.cmd('state')['frame']
    def wait(s, n):
        t = s.frame() + n
        while s.frame() < t: time.sleep(.01)
    def ram(s, a): return int(s.cmd('read_ram', addr=a, len=1)['hex'], 16)
    def shot(s, n, layer='ui'): return s.cmd('screenshot', layer=layer, path='%s/%s.png' % (s.dir, n))
    def pad(s, b): s.cmd('pad', buttons=b, frames=4); time.sleep(.25)
    def quit(s): s.cmd('quit'); return s.p.wait(60)
if __name__ == '__main__' and what == 'look':
    w = Window('look'); print(json.dumps(w.cmd('state'))[:1500]); w.wait(500); print(w.shot('game')); print(w.cmd('menu', open=True)); time.sleep(.5)
    for i in range(16):
        w.shot('m%02d' % i); print(w.cmd('menu', nav='down')); time.sleep(.15)
    print(w.cmd('help')); print('exit', w.quit())
if __name__ == '__main__' and what == 'god':   # God mode row worked by the controller alone; kept after a restart; speed
    w = Window('god'); w.wait(120); w.pad('rightshoulder'); time.sleep(.5); print('menu open by RB:', w.cmd('state')['menu_open'])
    for _ in range(5): w.pad('dpdown')
    w.shot('1row'); w.pad('a'); w.shot('2in'); w.pad('a'); w.shot('3on'); w.pad('b'); w.pad('b'); time.sleep(.3); print('menu after B B:', w.cmd('state')['menu_open'])
    t = time.time(); f = w.frame(); time.sleep(8); print('frames per second %.2f' % ((w.frame() - f) / (time.time() - t))); print(json.dumps(w.cmd('headroom'))[:900]); print('exit', w.quit())
    os.system('grep -n -i god %s/config.ini' % w.dir)
    w = Window('god', keep=True); w.wait(60); w.cmd('menu', open=True)
    for _ in range(5): w.cmd('menu', nav='down'); time.sleep(.2)
    w.shot('4again'); print('exit', w.quit())
if __name__ == '__main__' and what == 'flash':   # Reduced flashing: off at first, switched by the controller, kept, taken away again; replay capture off
    def row(w, tag):   # the page is found by looking at the pictures: DOWNS in the environment
        w.pad('rightshoulder'); time.sleep(.5)
        for _ in range(int(os.environ['DOWNS'])): w.pad('dpdown')
        w.pad('a'); w.shot(tag)
    ini = lambda w: os.system('grep -n -i -E "flash|god|replay" %s/config.ini' % w.dir)
    w = Window('flash'); w.wait(120); row(w, '1off'); w.pad('a'); w.shot('2on'); w.pad('b'); w.pad('b'); w.wait(400); w.shot('game', 'game')
    t = time.time(); f = w.frame(); time.sleep(8); print('frames per second %.2f' % ((w.frame() - f) / (time.time() - t))); print('exit', w.quit()); ini(w)
    w = Window('flash', keep=True); w.wait(60); row(w, '3again'); w.pad('a'); w.shot('4offagain'); print('exit', w.quit()); ini(w)
