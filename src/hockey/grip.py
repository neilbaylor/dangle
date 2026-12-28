import sys
from playwright.sync_api import sync_playwright
s=open('index.html').read().replace("window.G={S,","window.G={cam,T,gTop,gLow,S,");open('dbg.html','w').write(s)
P=[(0,0),(.6,.1),(-.6,.1),(-.6,.34),(.1,-.5)]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':460,'height':460},device_scale_factor=1.4);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  # zoom the player's own eye onto the hands
  pg.evaluate("""()=>{const o=G.R.render.bind(G.R);G.R.render=(s,c)=>{if(window.Z&&c.isPerspectiveCamera){const m=new G.T.Vector3(),n=new G.T.Vector3();G.gTop.h.updateWorldMatrix(true,false);G.gLow.h.updateWorldMatrix(true,false);m.setFromMatrixPosition(G.gTop.h.matrixWorld);n.setFromMatrixPosition(G.gLow.h.matrixWorld);m.lerp(n,.5);if(Z.length){c.position.x=m.x+Z[0];c.position.y=m.y+Z[1];c.position.z=m.z+Z[2]}c.lookAt(m);c.fov=Z.length?40:36;c.updateProjectionMatrix();c.updateMatrixWorld()}o(s,c)}}""")
  i=0
  for h in(1,-1):
    for x,y in P:
      pg.evaluate(f"window.Z=0;G.S.user=true;G.S.hand={h};G.reset();G.S.hold=true;for(let i=0;i<50;i++)G.step(.0167);G.S.tx={x*h};G.S.ty={y};for(let i=0;i<22;i++)G.step(.0167);window.Z=true;0")
      pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.wait_for_timeout(120);pg.screenshot(path=f'g{i}.png');i+=1
  pg.evaluate("G.S.hand=1;G.reset();G.S.hold=true;for(let i=0;i<50;i++)G.step(.0167);0")
  for z in("[.5,.25,-.7]","[-.8,.1,-.3]","[.1,-.35,-.8]","[.8,.2,.1]","[0,.9,.05]"):
    pg.evaluate(f"window.Z={z};0");pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.wait_for_timeout(120);pg.screenshot(path=f'g{i}.png');i+=1
  b.close()
