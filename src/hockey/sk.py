from playwright.sync_api import sync_playwright
s=open('index.html').read().replace("window.G={S,","window.G={cam,T,legs,S,");open('dbg.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':520,'height':520},device_scale_factor=1.6);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("""()=>{const o=G.R.render.bind(G.R);G.R.render=(s,c)=>{if(window.Z&&c.isPerspectiveCamera){const m=new G.T.Vector3();const g=Z[4]?G.R&&null:null;G.legs[0].a.updateWorldMatrix(true,false);G.legs[1].a.updateWorldMatrix(true,false);const n=new G.T.Vector3();m.setFromMatrixPosition(G.legs[0].a.matrixWorld);n.setFromMatrixPosition(G.legs[1].a.matrixWorld);m.lerp(n,.5);m.y+=.14;c.position.set(m.x+Z[0],m.y+Z[1],m.z+Z[2]);c.lookAt(m);c.fov=Z[3];c.updateProjectionMatrix();c.updateMatrixWorld()}o(s,c)}}""")
  pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;for(let i=0;i<50;i++)G.step(.0167);0")
  for i,z in enumerate(("[.9,.35,-.6,34]","[.15,.9,-.05,34]","[-.8,.2,.5,34]","[0,.25,-1.1,34]")):
    pg.evaluate(f"window.Z={z};0");pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.wait_for_timeout(100);pg.screenshot(path=f'k{i}.png')
  b.close()
