from playwright.sync_api import sync_playwright
s=open('index.html').read().replace("window.G={S,","window.G={cam,T,S,");open('dbg.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':600},device_scale_factor=1.4);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#hint,#bot,.hud{display:none!important}')
  pg.evaluate("""()=>{const o=G.R.render.bind(G.R);G.R.render=(s,c)=>{if(window.CU){c.position.set(G.gl.x+.3,1.45,G.gl.z+3.1);c.fov=46;c.lookAt(G.gl.x+.1,.5,G.gl.z);c.updateProjectionMatrix();c.updateMatrixWorld()}o(s,c)}}""")
  snap=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))"),pg.wait_for_timeout(150),pg.screenshot(path=n))
  pg.evaluate("window.CU=0;G.S.user=true;G.reset();G.S.hold=true;G.S.tx=.3;while(G.S.pz-G.gl.z>3.2)G.frame(.0167);G.gl.bite=0;G.gl.x=G.S.px*.72-.45;G.gl.v=0;G.shoot(0);window.CU=1;while(G.S.phase=='shot')G.step(.004)")
  for i,n in enumerate((2,4,6,14)): pg.evaluate(f"for(let i=0;i<{n};i++)G.frame(.0125)");snap(f'k{i}.png')
  print(pg.inner_text('#call'));pg.evaluate("window.CU=0;for(let i=0;i<14;i++)G.frame(.0125)");snap('k4.png')
  # arm check, both hands, both sides
  for j,(h,x) in enumerate(((1,.4),(1,-.4),(-1,.4),(-1,-.4))):
    pg.evaluate(f"G.S.hand={h};G.reset();G.S.hold=true;G.S.tx={x};while(G.S.pz-G.gl.z>4)G.frame(.0167);G.shoot(.5);while(G.S.phase=='shot')G.step(.0167);for(let i=0;i<55;i++)G.frame(.0167)");snap(f'm{j}.png')
  b.close()
