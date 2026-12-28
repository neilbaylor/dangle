# clean pictures (no text) of both looks: title view and between shots
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for era,d in(('modern','hockey'),('vintage','classic')):
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto(f'file:///home/claude/{d}/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#edge{display:none!important}')
    pg.evaluate("()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;const r=G.R.render.bind(G.R);window.quiet=f=>{G.R.render=()=>{};f();G.R.render=r}}")
    D=lambda s:pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{quiet(()=>(0,eval)(s));G.frame(1e-6);r(0)}))",s)
    def shot(n): pg.wait_for_timeout(400);pg.screenshot(path=f'/tmp/m2/pl_{era}_{n}.jpg',type='jpeg',quality=88,timeout=90000)
    D("G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true;G.S.tx=-.2;while(G.S.pz-G.gl.z>9)G.frame(1/60);for(let i=0;i<8;i++)G.frame(1/60)");shot('title')
    D("G.S.hand=-1;G.reset();G.S.hold=true;G.S.tx=.2;while(G.S.pz-G.gl.z>9)G.frame(1/60);for(let i=0;i<8;i++)G.frame(1/60)");shot('titleR')
    D("G.S.hand=1;G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>4)G.frame(1/60);G.shoot(.5);for(let i=0;i<90;i++)G.frame(1/60)");shot('wait')
  b.close()
