# The corner title's kick and glints when he bites, old build against new, stopped at a few moments of it (3D hidden): glintsame.py OLD_OUT NEW_OUT
import sys,functools,threading,http.server,io
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
NO="for(const C of [WebGL2RenderingContext])for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])C.prototype[f]=function(){};"
R=[];TS=(120,200,260,340,450,600)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for i,f in enumerate(sys.argv[1:3]):
   for era in('modern','vintage'):
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=f));threading.Thread(target=srv.serve_forever,daemon=True).start()
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(200000);pg.add_init_script(NO+f"localStorage.setItem('dangle-two','2,'+Date.now());localStorage.setItem('dangle-era','{era}')")
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    def h(rt,_=0):
      s=open(f'{f}/{era}/game.js').read();a='  function tell(dir) {';rt.fulfill(body=s.replace(a,'  window.BITE=()=>tell(1);\n'+a),content_type='text/javascript')
    pg.route(f'**/{era}/game.js',h);pg.goto(f'http://127.0.0.1:{srv.server_port}/');pg.wait_for_function("window.DANGLE&&DANGLE.at1",polling=100);pg.wait_for_timeout(2300)
    pg.add_style_tag(content='canvas,.still,#vig,#score{opacity:0!important}');pg.touchscreen.tap(195,640);pg.wait_for_timeout(1600)
    for t in TS:
      pg.evaluate("t=>{BITE();for(const a of document.querySelector('.look[data-on] #home').getAnimations({subtree:true}))if(!(a instanceof CSSTransition)){a.pause();a.currentTime=t}}",t);pg.wait_for_timeout(150)
      R.append((i,era,t,np.asarray(Image.open(io.BytesIO(pg.screenshot(clip={'x':0,'y':0,'width':200,'height':130}))).convert('RGB')).astype(int)));pg.evaluate("()=>{for(const a of document.querySelector('.look[data-on] #home').getAnimations({subtree:true}))a.cancel()}")
    c.close()
  b.close()
n=len(R)//2
for (_,e,t,x),(_,e2,t2,y) in zip(R[:n],R[n:]):
  d=abs(x-y).max(2);print(e,t,'ms: pixels that differ',int((d>0).sum()),'over 16:',int((d>16).sum()),'most',int(d.max()))
Image.fromarray(np.vstack([np.hstack([x,y]) for (_,_,_,x),(_,_,_,y) in list(zip(R[:n],R[n:]))[:4]]).astype('uint8')).save('/tmp/m2/glints.png')
