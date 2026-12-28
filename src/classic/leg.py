import sys
from playwright.sync_api import sync_playwright
f,out=sys.argv[1],sys.argv[2]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/classic/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("sd=>{Math.random=()=>(sd=sd*16807%2147483647)/2147483647}",7)
  pg.evaluate("()=>{const r=G.R.render.bind(G.R);window.quiet=f=>{G.R.render=()=>{};f();G.R.render=r}}")
  D=lambda s:pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{quiet(()=>(0,eval)(s));G.frame(1e-6);r(0)}))",s)
  D("G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>4.2)G.frame(1/60);for(let i=0;i<4;i++)G.frame(1/60)");pg.wait_for_timeout(300);pg.screenshot(timeout=90000,path='/tmp/m2/l0.png')
  D("G.shoot(.4);for(let i=0;i<14;i++)G.frame(1/60)");pg.wait_for_timeout(300);pg.screenshot(timeout=90000,path='/tmp/m2/l1.png')
  D("for(let i=0;i<12;i++)G.frame(1/60)");pg.wait_for_timeout(300);pg.screenshot(timeout=90000,path='/tmp/m2/l2.png')
  D("for(let i=0;i<40;i++)G.frame(1/60)");pg.wait_for_timeout(300);pg.screenshot(timeout=90000,path='/tmp/m2/l3.png')
  b.close()
import subprocess
subprocess.run(['montage','/tmp/m2/l0.png','/tmp/m2/l1.png','/tmp/m2/l2.png','/tmp/m2/l3.png','-tile','4x','-geometry','480x+3+3',out])
