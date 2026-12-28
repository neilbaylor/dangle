from playwright.sync_api import sync_playwright
s=open('index.html').read().replace("window.G={S,","window.G={cam,T,S,");open('dbg.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':600},device_scale_factor=1.4);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#hint,#bot,.hud,#call{display:none!important}')
  pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;G.S.tx=.45;while(G.S.pz-G.gl.z>3)G.frame(.0167);G.gl.bite=0;G.gl.x=G.S.px*.72-.24;G.gl.v=0;G.shoot(.85)")
  pg.evaluate("""()=>{const o=G.R.render.bind(G.R);G.R.render=(s,c)=>{if(window.CU){c.position.set(G.gl.x+.75,1.15,G.gl.z+1.75);c.fov=42;c.lookAt(G.gl.x+.2,.72,G.gl.z);c.updateProjectionMatrix();c.updateMatrixWorld()}o(s,c)}}""")
  t=0
  pg.evaluate("window.CU=1;while(G.S.phase=='shot'&&G.S.pz-G.gl.z>.75)G.step(.004)")
  for i,n in enumerate((0,6,4,6,10,20,40)):
    pg.evaluate(f"for(let i=0;i<{n};i++)G.frame(.0125)");pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.screenshot(path=f'gs{i}.png');print(pg.evaluate("[G.S.phase,G.gl.caught,+G.S.py.toFixed(2),+(G.S.t-G.gl.st).toFixed(2)]"))
  pg.evaluate("window.CU=0;G.reset();G.S.hold=true;for(let i=0;i<50;i++)G.frame(.0167);");pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.screenshot(path='gs7.png')
  b.close()
