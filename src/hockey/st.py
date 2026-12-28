from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':700});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#hint{display:none!important}')
  snap=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.0001);r()}))"),pg.wait_for_timeout(250),pg.screenshot(path=n))
  F=lambda n:pg.evaluate(f"for(let i=0;i<{n};i++)G.frame(.0167)")
  info=lambda:print(pg.evaluate("[G.S.phase,+G.S.bx.toFixed(2),+G.S.bz.toFixed(2),+G.S.v.toFixed(1),+G.S.by.toFixed(2),+G.S.skid.toFixed(2),G.gl.caught]"))
  # deke and score, watch the stop
  pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>7.5)G.step(.0167);G.S.tx=-.66;while(G.gl.bite<=0)G.step(.0167);G.S.tx=.66;for(let i=0;i<22;i++)G.step(.0167);G.shoot(.4)")
  for i,n in enumerate((14,14,10,9,9,45)):
    F(n);info();snap(f't{i}.png')
  # glove save
  pg.evaluate("G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>8)G.step(.0167);G.S.tx=.35;for(let i=0;i<14;i++)G.step(.0167);G.shoot(.75)")
  for i,n in enumerate((8,8,14,20,60)):
    F(n);info();snap(f's{i}.png')
  b.close()
