# top-hand and shadow close-ups in many thumb positions: hold.py file out hand
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out,hand=sys.argv[1],sys.argv[2],int(sys.argv[3])
P=[(0,0),(.3,.1),(.55,.05),(.65,.35),(-.3,.1),(-.6,.2),(-.62,.4),(.1,-.5)]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' else 0)
  pg.route('**/three.min.js',lambda q:q.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("()=>{window.R0=G.R.render.bind(G.R)}");fs=[]
  for c,(x,y) in enumerate(P):
    pg.evaluate(f"()=>new Promise(r=>requestAnimationFrame(()=>{{let sd=7;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;G.R.render=()=>{{}};G.S.user=true;G.S.hand={hand};G.reset();G.S.hold=true;for(let i=0;i<60;i++)G.frame(1/60);G.S.tx={x*hand};G.S.ty={y};for(let i=0;i<40;i++)G.frame(1/60);G.R.render=R0;G.frame(1e-5);r()}}))")
    fn=f'/tmp/m2/hd_{hand}_{c}.png';pg.wait_for_timeout(150);pg.screenshot(path=fn,clip={'x':0,'y':470,'width':390,'height':290});fs.append(fn)
  b.close()
subprocess.run(['montage',*fs,'-tile','4x','-geometry','480x+3+3',out])
