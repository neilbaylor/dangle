# (The four small pictures in the switches are left out: this headless Chromium draws them cropped in one of two ways from run to run, in the old build too.)
# Is the page's own drawing (everything but the 3D rink) the same, pixel for pixel, in two builds? Each is opened in both looks, the rink is hidden, every animation is
# stopped at a given moment, and the screens are compared: the opening screen at rest, mid-pulse, and the between-shots screen at rest and mid-pulse.
#   python3 uisame.py OLD_OUT NEW_OUT [tag]     -> prints differing pixels per screen; pictures and differences in /tmp/m2/same_TAG_*.png
import sys, http.server, threading, functools, subprocess
from playwright.sync_api import sync_playwright
OLD, NEW = sys.argv[1], sys.argv[2]
TAG = (sys.argv[3:] or ['x'])[0]
THREE = '/home/claude/hockey/node_modules/three/build/three.min.js'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
def serve(d):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv.server_port
# every animation set to time t of its own clock (finished ones stay finished); infinite ones are thereby all at the same point of their cycle
# rest = half a millisecond into a pulse (exactly on the turn of a cycle the old ring's last keyframe could show for one frame)
FREEZE = "t=>{for(const a of document.getAnimations()){const e=a.effect.getComputedTiming().endTime;a.pause();a.currentTime=e==Infinity?t:Math.min(t,e)}}"
HIDE = "()=>{const s=document.createElement('style');s.textContent='canvas,.still,#vig,#call,#score,.tog img{opacity:0!important}';document.head.append(s)}"
def shots(b, out, era, w, h, name):
    c = b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True, device_scale_factor=2); pg = c.new_page(); pg.set_default_timeout(200000)
    pg.add_init_script(f"localStorage.setItem('dangle-era','{era}');localStorage.setItem('dangle-two','2,'+Date.now());for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','drawRangeElements'])WebGL2RenderingContext.prototype[f]=function(){{}}")  # no 3D drawing: this machine does it in software, far too slowly, and the rink is hidden here anyway
    pg.route('**/three.min.js', lambda r: r.fulfill(path=THREE, content_type='text/javascript'))
    pg.goto(f'http://127.0.0.1:{serve(out)}/'); pg.wait_for_function("window.DANGLE&&DANGLE.at1"); pg.wait_for_timeout(2600); pg.evaluate(HIDE); fs = []
    for tag, t in (('home-pulse', 190000 + 600), ('home-pulse2', 190000 + 1300), ('home-draw', 11000 * 20 + 2200), ('home-rest', 190000.5)):
        pg.evaluate(FREEZE, t); f = f'/tmp/m2/same_{TAG}_{name}_{era}_{w}_{tag}.png'; pg.screenshot(path=f); fs.append((tag, f))
    pg.evaluate("location.hash='x'")  # (nothing listens: a marker in the log)
    pg.touchscreen.tap(w // 2, int(h * .84)); pg.wait_for_function("DANGLE.at()=='wait'", timeout=200000); pg.wait_for_timeout(1500)
    for tag, t in (('wait-pulse', 190000 + 600), ('wait-rest', 190000.5)):
        pg.evaluate(FREEZE, t); f = f'/tmp/m2/same_{TAG}_{name}_{era}_{w}_{tag}.png'; pg.screenshot(path=f); fs.append((tag, f))
    c.close(); return fs
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for era, w, h in (('modern', 390, 760), ('vintage', 430, 932), ('vintage', 320, 568), ('modern', 844, 390)):
        A = shots(b, OLD, era, w, h, 'old'); B = shots(b, NEW, era, w, h, 'new')
        for (tag, fa), (_, fb) in zip(A, B):
            d = f'/tmp/m2/same_{TAG}_diff_{era}_{w}_{tag}.png'
            r = subprocess.run(['compare', '-metric', 'AE', fa, fb, d], capture_output=True, text=True); n = r.stderr.strip().split()[0] if r.stderr.strip() else '?'
            r2 = subprocess.run(['compare', '-metric', 'AE', '-fuzz', '3%', fa, fb, 'null:'], capture_output=True, text=True); n2 = r2.stderr.strip().split()[0] if r2.stderr.strip() else '?'
            print(f'{era:8s} {w}x{h} {tag:12s} differing pixels {n:>8s}   (by more than 3%: {n2})'); bad += n not in ('0',)
    b.close()
print('screens that differ:', bad)
