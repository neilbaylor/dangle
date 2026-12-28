from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.3);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#hint,#bot{display:none!important}')
  sn=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))"),pg.wait_for_timeout(220),pg.screenshot(path=n))
  F=lambda n:pg.evaluate(f"for(let i=0;i<{n};i++)G.frame(.0167)")
  for tag,setup,side in(('w',"G.gl.bite=.7;G.gl.dir=-1;G.gl.x=-.4;",.6),('s',"G.S.tx=0;G.S.pv=0;G.gl.x=G.S.px*.7;",.1)):
    pg.evaluate(f"G.S.user=true;G.reset();G.S.hold=true;G.S.tx=-.3;while(G.S.pz-G.gl.z>5)G.frame(.0167);G.S.tx={side};for(let i=0;i<14;i++)G.frame(.0167);{setup}G.shoot(.45)")
    for i,n in enumerate((4,9,12,14,30)):
      F(n);sn(f'{tag}{i}.png');print(tag,pg.evaluate("[G.S.phase,+G.S.px.toFixed(2),+G.S.py.toFixed(2),+G.S.pz.toFixed(2),+G.S.bz.toFixed(1),+G.S.v.toFixed(1)]"))
  b.close()
