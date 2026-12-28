import subprocess
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/classic/index.html#still',wait_until='domcontentloaded')
  pg.evaluate("()=>{const r=G.R.render.bind(G.R);window.quiet=f=>{G.R.render=()=>{};f();G.R.render=r}}")
  D=lambda s:pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{quiet(()=>(0,eval)(s));G.frame(1e-6);r(0)}))",s)
  n=pg.evaluate("()=>{let n=0;quiet(()=>{const S=G.S;S.user=true;for(let q=0;q<60&&S.phase!='goal';q++){S.hand=1;G.gl.mem.length=0;S.goals=0;G.reset();S.hold=true;const d=q%2?1:-1;while(S.phase=='skate'){const g=S.pz-G.gl.z;S.tx=g>6.5?-.35*d:g>4.4?.62*d:-.62*d;G.frame(1/60);if(g<2.4)G.shoot(.5)}let i=0;while((S.phase=='shot')&&i++<200)G.frame(1/60);n=q}});return n+' '+G.S.phase}");print(n)
  D("for(let i=0;i<24;i++)G.frame(1/60)");pg.wait_for_timeout(900);pg.screenshot(path='/tmp/m2/go1.png',timeout=90000)
  b.close()
