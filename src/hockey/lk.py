from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.6);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  sn=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))"),pg.wait_for_timeout(200),pg.screenshot(path=n))
  pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;0")
  for i,n in enumerate((30,60,45,25)):
    pg.evaluate(f"for(let i=0;i<{n};i++)G.step(.0167);0");sn(f'l{i}.png')
  print(pg.evaluate("G.R.info.render.triangles"))
  pg.evaluate("G.shoot();for(let i=0;i<16;i++)G.step(.0167);0");sn('l4.png')
  pg.evaluate("for(let i=0;i<50;i++)G.step(.0167);0");sn('l5.png')
  b.close()
