from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#ui{display:none!important}')
  sn=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.004);r()}))"),pg.screenshot(path=n))
  pg.evaluate("G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true;for(let i=0;i<45;i++)G.frame(.0167);0");sn('r0.png')
  pg.evaluate("G.S.tx=-.5;while(G.S.pz-G.gl.z>8)G.frame(.0167);0");sn('r1.png')
  pg.evaluate("G.S.tx=.5;while(G.S.pz-G.gl.z>5)G.frame(.0167);0");sn('r2.png')
  pg.evaluate("G.S.tx=-.5;while(G.S.pz-G.gl.z>2.4&&G.S.phase=='skate')G.frame(.0167);0");sn('r3.png')
  pg.evaluate("G.shoot(.6);for(let i=0;i<5;i++)G.frame(.0167);0");sn('r4.png')
  pg.evaluate("for(let i=0;i<80;i++)G.frame(.0167);0");sn('r5.png')
  b.close()
