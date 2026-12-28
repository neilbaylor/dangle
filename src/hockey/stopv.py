import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#ui{display:none!important}')
  pg.evaluate("window.q=0;G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true;G.S.tx=.3;while(G.S.pz-G.gl.z>4.5)G.frame(.0167);G.S.tx=-.5;for(let i=0;i<14;i++)G.frame(.0167);G.shoot(.5);window.t0=G.S.t;0")
  for i in range(12):
    print(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{for(let i=0;i<8;i++)G.frame(.0167);const S=G.S;r([S.phase,(S.t-t0).toFixed(2),'v',S.v.toFixed(1),'bz',S.bz.toFixed(2),'skid',S.skid.toFixed(2),'gz',G.gl.z.toFixed(2),'foc',S.foc.toFixed(2)].join(' '))}))"));pg.screenshot(path=f's{i:02d}.png')
  b.close()
