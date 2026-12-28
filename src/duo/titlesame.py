# the opening screen, settled, against a build from before this work (make one: check the old commit out, build, copy out/ to /tmp/m2/out_base): pixel for pixel with the rink hidden, and every piece in the same box. titlesame.py [#title-x]
import sys,subprocess,http.server,threading,functools,numpy as np,cv2
from playwright.sync_api import sync_playwright
H=(sys.argv+[''])[1]
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
def serve(d):
  s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start();return f'http://127.0.0.1:{s.server_port}/'
U={'old':serve('/tmp/m2/out_base'),'new':serve('/home/claude/duo/out')}
bad=0
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for w,h,e in((390,760,'modern'),(390,760,'vintage'),(390,664,'modern'),(320,568,'vintage'),(430,860,'modern'),(844,390,'vintage')):
    im={};lay={}
    for k in('old','new'):
      c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,device_scale_factor=2);pg=c.new_page();pg.set_default_timeout(120000)
      pg.add_init_script(f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())")
      pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
      pg.goto(U[k]+(H if k=='new' else ''));pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()");pg.wait_for_timeout(4200)
      pg.add_style_tag(content='canvas,.still,#vig,#edge{visibility:hidden!important}')
      pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=7600})")
      lay[k]=pg.evaluate("[...document.querySelectorAll('.look[data-on] #ui *')].filter(e=>!e.matches('.wr')).map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height].map(v=>Math.round(v*100)/100).join()}).join(';')")
      f=f'/tmp/m2/same_{k}.png';pg.screenshot(path=f,timeout=90000);im[k]=cv2.imread(f);c.close()
    d=np.abs(im['old'].astype(int)-im['new'].astype(int)).max(2);n=int((d>0).sum());ok=n==0 and lay['old']==lay['new'];bad+=not ok
    print('ok  ' if ok else 'FAIL',f'{w}x{h} {e}: pixels that differ {n} (largest difference {int(d.max())}), boxes of every piece the same: {lay["old"]==lay["new"]}')
    if n: cv2.imwrite(f'/tmp/m2/same_diff_{w}x{h}.png',(d>0).astype(np.uint8)*255)
  b.close()
print('bad',bad)
