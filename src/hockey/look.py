from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.6);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#hint,#bot{display:none!important}')
  sn=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))"),pg.wait_for_timeout(200),pg.screenshot(path=n))
  pg.evaluate("G.S.user=true;G.S.t=4;G.reset();G.S.hold=true;for(let i=0;i<14;i++)G.step(.0167)");sn('l0.png')
  pg.evaluate("G.S.tx=-.5;while(G.S.pz-G.gl.z>9)G.step(.0167)");sn('l1.png')
  pg.evaluate("G.S.tx=.6;while(G.S.pz-G.gl.z>4)G.step(.0167);G.gl.bite=.6;G.gl.dir=-1;for(let i=0;i<8;i++)G.step(.0167);G.shoot(.7);while(G.S.phase=='shot')G.step(.0167);for(let i=0;i<8;i++)G.step(.0167)");sn('l2.png')
  pg.evaluate("G.view('goalie');for(let i=0;i<40;i++)G.step(.0167)");sn('l3.png')
  b.close()
