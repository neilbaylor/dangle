# What the corner title's kick costs the page when he bites, in the middle of a rush: bitecost.py OUT_DIR...   Main-thread style / layout / paint time and paints under a 4x throttle, over 0.75 s after a bite against 0.7 s before it; first bite and later ones.
import sys,functools,threading,http.server,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
NO="for(const C of [WebGL2RenderingContext,WebGLRenderingContext])for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])C.prototype[f]=function(){};"
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for r in range(2):
   for f in sys.argv[1:]:
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=f));threading.Thread(target=srv.serve_forever,daemon=True).start()
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script(NO+"localStorage.setItem('dangle-two','2,'+Date.now())")
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    def h(rt,_=0):
      s=open(f'{f}/modern/game.js').read();a='  function tell(dir) {';assert s.count(a)==1;rt.fulfill(body=s.replace(a,'  window.BITE=()=>tell(1);\n'+a),content_type='text/javascript')
    pg.route('**/modern/game.js',h);pg.goto(f'http://127.0.0.1:{srv.server_port}/');pg.wait_for_function("window.DANGLE&&DANGLE.at1",polling=100);pg.wait_for_timeout(2500)
    s=c.new_cdp_session(pg);s.send('Emulation.setCPUThrottlingRate',{'rate':4})
    pg.touchscreen.tap(195,640);pg.wait_for_timeout(1100)
    b.start_tracing(page=pg,categories=['-*','devtools.timeline','blink.animations']);pg.evaluate("console.timeStamp('a')");pg.wait_for_timeout(700);pg.evaluate("console.timeStamp('b1');BITE();console.timeStamp('b1e')");pg.wait_for_timeout(750);pg.evaluate("console.timeStamp('b2');BITE();console.timeStamp('b2e')");pg.wait_for_timeout(750);pg.evaluate("console.timeStamp('z')")
    ev=json.loads(b.stop_tracing())['traceEvents'];at=pg.evaluate("DANGLE.at()");M={e['args']['data']['message']:e['ts'] for e in ev if e['name']=='TimeStamp'}
    def w(x,y):
      T={}
      for e in ev:
        if e.get('ph')=='X' and x<=e['ts']<y and e['name'] in('UpdateLayoutTree','Layout','PrePaint','Paint','Layerize','Commit'):
          t=T.setdefault(e['name'],[0,0,0]);t[0]+=1;t[1]+=e.get('tdur',e['dur'])/1000;t[2]=max(t[2],e.get('tdur',e['dur'])/1000)
      return '  '.join(f"{k} {v[0]}x {v[1]:.1f} ms (most {v[2]:.1f})" for k,v in sorted(T.items()) if k!='Commit')
    print(f[-26:],'at',at);print('   before  ',w(M['a'],M['b1']));print('   1st bite',w(M['b1'],M['b2']),' call itself',round((M['b1e']-M['b1'])/1000,1));print('   2nd bite',w(M['b2'],M['z']),' call itself',round((M['b2e']-M['b2'])/1000,1));c.close()
  b.close()
