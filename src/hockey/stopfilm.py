# the stop as a strip, from his eyes: stopfilm.py FILE OUT [zoom y-crop]
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out=sys.argv[1],sys.argv[2];fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.6);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("sd=>{Math.random=()=>(sd=sd*16807%2147483647)/2147483647}",7)
  pg.evaluate("()=>{const r=G.R.render.bind(G.R);window.quiet=f=>{G.R.render=()=>{};f();G.R.render=r}}")
  D=lambda s:pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{quiet(()=>(0,eval)(s));G.frame(1e-6);r(0)}))",s)
  n=0
  for hand,dist in((1,3.6),(-1,6.5)):
    D(f"G.S.user=true;G.S.hand={hand};G.reset();G.S.hold=true;G.S.tx=.2;while(G.S.pz-G.gl.z>{dist})G.frame(1/60);G.shoot(.4)")
    for k in (6,5,5,6,7,8,12):
      D(f"for(let i=0;i<{k};i++)G.frame(1/60)");pg.wait_for_timeout(120);q=f'/tmp/m2/sf{n}.png';pg.screenshot(timeout=90000,path=q,clip=dict(x=0,y=300,width=390,height=460));fs.append(q);n+=1
  b.close()
subprocess.run(['montage',*fs,'-tile','7x','-geometry','290x+2+2',out])
