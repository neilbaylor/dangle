# The game's own judgement of the phone (sharpness, mirror, half rate, screen beat) through a whole visit on a made-up screen: qwatch.py HZ COST_MS OUT_DIR...  [-n]
#  The page's frames are handed out on a grid of HZ, a frame that overruns misses its slot, and each frame burns COST_MS (x sharpness squared, for the part a graphics chip would take; "a+b" = fixed + by sharpness).
#  Prints every change of its judgement with the moment it came, and at the end how the frames fell in each stretch.
import sys,re,functools,threading,http.server
from playwright.sync_api import sync_playwright
HZ=float(sys.argv[1]);C=(sys.argv[2]+'+0').split('+');fs=[x for x in sys.argv[3:] if x[0]!='-']
class H(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
INIT="""for(const C of [WebGL2RenderingContext,WebGLRenderingContext])for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])C.prototype[f]=function(){};
(()=>{const B=1000/%f,FIX=%f,PX=%f;let q=[],id=0,on=false,tick=0;const ch=new MessageChannel();window.QS={};window.QL=[];window.GAPS=[];let last=0,lastS='';
 const run=()=>{const now=performance.now();const n=Math.floor(now/B);if(n<=tick&&tick){return ch.port2.postMessage(0)}tick=n;on=false;const t=n*B,L=q;q=[];const fr=t-last;last=t;let live=false;
  for(const [i,f] of L)f(t);
  const Q=window.QS.cur?.();if(Q&&L.length){const c=FIX+PX*(Q.dpr/1.8)**2,e=performance.now()+c;while(performance.now()<e);const s=JSON.stringify([Q.dpr,Q.refl,+(1000/Q.half).toFixed(0),Q.held?1:0,+(+Q.q).toFixed(1)]);window.GAPS.push([t,fr,window.DANGLE?.at?.(),Q.n]);if(s!=lastS){QL.push([Math.round(t),window.DANGLE?.at?.(),window.QS.era(),s]);lastS=s}}};
 ch.port1.onmessage=run;const kick=()=>{if(!on){on=true;ch.port2.postMessage(0)}};
 window.requestAnimationFrame=f=>{q.push([++id,f]);kick();return id};window.cancelAnimationFrame=i=>{q=q.filter(x=>x[0]!=i)}})();"""%(HZ,float(C[0]),float(C[1]))
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in fs:
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=f));threading.Thread(target=srv.serve_forever,daemon=True).start();print('=====',f,HZ,'Hz',sys.argv[2],'ms')
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script(INIT)
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    for era in('modern','vintage'):
      def h(r,_=0,*,era=era):
        s=open(f'{f}/{era}/game.js').read();a='  R.setPixelRatio(Q.dpr);\n';i=s.index(a);r.fulfill(body=s[:i]+f"(window.QS.all??={{}}).{era}=Q;window.QS.era=()=>window.DANGLE.now?.();window.QS.cur=()=>window.QS.all[window.DANGLE.now?.()];\n"+s[i:],content_type='text/javascript')
      pg.route(f'**/{era}/game.js',h)
    pg.goto(f'http://127.0.0.1:{srv.server_port}/');at=[]
    T=lambda k:at.append((pg.evaluate('performance.now()'),k))
    pg.wait_for_function("window.DANGLE&&DANGLE.at1",polling=50);T('home');pg.wait_for_timeout(5000)
    for i in range(3):
      T(f'rush {i+1}');pg.touchscreen.tap(195,640 if i==0 else 330);pg.wait_for_timeout(500);pg.wait_for_function("DANGLE.at()=='wait'",polling=100);T(f'between {i+1}');pg.wait_for_timeout(2500)
    T('look switch');pg.tap('.look[data-on] #eV');pg.wait_for_timeout(1000);pg.wait_for_function("DANGLE.at()=='wait'",polling=100);T('between, vintage');pg.wait_for_timeout(1500)
    T('switch back');pg.evaluate("[...document.querySelectorAll('.look[data-on] #eM')].pop().click()");pg.wait_for_timeout(1000);pg.wait_for_function("DANGLE.at()=='wait'",polling=100);T('end')
    for x in pg.evaluate('QL'):
      k=[n for t,n in at if t<=x[0]+20];print(f"  {x[0]/1000:7.2f} s {(k or ['loading'])[-1]:16s} {x[2]}: [sharp, mirror, half, held by the phone, beat] {x[3]}")
    G=pg.evaluate('GAPS')
    for (t,k),(u,_) in zip(at,at[1:]):
      g=[x[1] for x in G if t<x[0]<=u and x[1]<400];print(f"  {k:18s} {len(g):4d} frames, {len(g)/max(1,sum(g))*1000:5.1f} a second, over 1.5 beats {sum(x>1.5*1000/HZ for x in g):3d}, over 22 ms {sum(x>22 for x in g):3d}, longest {max(g or [0]):.0f}, late ones at {[round((x[0]-t)/1000,2) for x in G if t<x[0]<=u and 1.5*1000/HZ<x[1]<400][:20]} s")
    print('  saved for the next visit',pg.evaluate("localStorage.getItem('dangle-q3')"))
    c.close()
  b.close()
