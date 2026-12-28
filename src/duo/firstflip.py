# the first flip to the other look, made soon after the page appears, on a slowed-down processor: firstflip.py [OUT dir ...] [-c CPU slowdown, default 4] [-d delays in s, default 1,2,4,8]
# prints for each: when the first look was up, when the other was ready if left alone, and for a tap at each delay: ms to the wipe starting, to the cover (if it came), to the new rink live, to all done; and the worst frame gap of the live look meanwhile
from playwright.sync_api import sync_playwright
import http.server,threading,functools,sys,json
a=sys.argv[1:];cpu=4;delays=[1,2,4,8];dirs=[]
while a:
  x=a.pop(0)
  if x=='-c': cpu=float(a.pop(0))
  elif x=='-d': delays=[float(v) for v in a.pop(0).split(',')]
  else: dirs.append(x)
dirs=dirs or ['/home/claude/duo/out']
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
I="""{const o=requestAnimationFrame;window.SLICES=[];window.M={gaps:[],ev:{}};let l=0;const f=t=>{if(l)M.gaps.push([Math.round(performance.now()),Math.round(t-l)]);l=t;o(f)};o(f);
const mark=(k)=>{if(M.t0&&!(k in M.ev))M.ev[k]=Math.round(performance.now()-M.t0)};
new MutationObserver(()=>{if(!window.DANGLE)return;if(document.getElementById('ring'))mark('wipe');if(document.getElementById('cover')?.classList.contains('on'))mark('cover');if(document.querySelector('#hold,.hold'))mark('hold');
 if(M.want&&DANGLE.now&&DANGLE.now()==M.want)mark('live');if(M.want&&DANGLE.now&&DANGLE.now()==M.want&&!document.getElementById('ring')&&document.querySelectorAll('.look[data-on]').length==1)mark('done')}).observe(document,{subtree:true,childList:true,attributes:true});
document.addEventListener('click',()=>{M.t0=performance.now();M.ev={}},true)}"""
def run(b,d,delay):
  srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=d));threading.Thread(target=srv.serve_forever,daemon=True).start()
  c=b.new_context(viewport={'width':260,'height':500},has_touch=True,is_mobile=True,device_scale_factor=1);pg=c.new_page();pg.set_default_timeout(180000);E=[]
  pg.on('pageerror',lambda e:E.append(str(e)[:300]));pg.add_init_script(I)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  cdp=c.new_cdp_session(pg);cdp.send('Emulation.setCPUThrottlingRate',{'rate':cpu})
  pg.goto(f'http://127.0.0.1:{srv.server_port}/');pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()");up=pg.evaluate("Math.round(performance.now())")
  if delay is None:
    pg.wait_for_function("DANGLE.two()==2");r={'first look up':up,'other ready, left alone':pg.evaluate("Math.round(performance.now())")-up}
    pg.wait_for_timeout(300);g=pg.evaluate(f"M.gaps.filter(g=>g[0]>{up}).map(g=>g[1])");r['worst gap while building']=max(g);r['gaps over 50ms']=sum(1 for x in g if x>50);r['frames']=len(g);S=pg.evaluate("SLICES");r['stretches of building']=len(S);r['work ms']=sum(x[0] for x in S);r['longest stretches (ms, game.js line)']=sorted(S,key=lambda x:-x[0])[:6]
  else:
    if delay=='ready': pg.wait_for_function("DANGLE.two()==2");pg.wait_for_timeout(600)
    else: pg.wait_for_timeout(delay*1000)
    t=pg.evaluate("M.want='vintage';M.gaps.length=0;DANGLE.two()")
    pg.tap('.look[data-on] #eV');pg.wait_for_function("M.ev.done");pg.wait_for_timeout(200)
    r=pg.evaluate("M.ev");g=pg.evaluate("M.gaps.map(g=>g[1])");r={'tap at':delay,'ready at tap':t==2,**r,'worst gap':max(g)}
  if E: r['errors']=E[:3]
  c.close();srv.shutdown();return r
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for delay in [None]+delays+['ready']:
    for d in dirs: print(d.rstrip('/').split('/')[-1].ljust(10),json.dumps(run(b,d,delay)),flush=True)
  b.close()
import os;os._exit(0)
