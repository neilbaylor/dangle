from playwright.sync_api import sync_playwright
import sys
s=open('index.html').read().replace("window.G={S,","window.G={cam,T,S,");open('dbg.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':560,'height':560},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:400]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/classic/dbg.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig,#edge{display:none!important}')
  pg.evaluate("""()=>{const o=G.R.render.bind(G.R);G.R.render=(s,c)=>{if(window.V3&&c.isPerspectiveCamera){const[a,b,f]=V3,g=G.gl;c.position.set(g.x+a[0],a[1],g.z+a[2]);c.fov=f;c.lookAt(g.x+b[0],b[1],g.z+b[2]);c.updateProjectionMatrix();c.updateMatrixWorld()}o(s,c)}}""")
  sn=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))"),pg.wait_for_timeout(80),pg.screenshot(path=n))
  pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>6)G.frame(.0167);0")
  for n,v in (('G0',"[[.1,1.62,3.4],[0,.85,0],36]"),('G1',"[[.35,1.7,1.7],[0,1.45,0],30]"),('G2',"[[-.7,.8,2.3],[0,.62,0],34]")):
    pg.evaluate(f"window.V3={v};0");sn(n+'.png')
  pg.evaluate("window.V3=0;G.gl.bite=.7;G.gl.bt=.4;G.gl.dir=-1;for(let i=0;i<16;i++)G.frame(.0167);0")
  for n,v in (('G3',"[[.1,1.6,3.0],[0,.6,0],38]"),('G4',"[[.6,1.2,1.7],[0,.75,0],34]")):
    pg.evaluate(f"window.V3={v};0");sn(n+'.png')
  pg.evaluate("window.V3=0;G.gl.bite=0;G.gl.x=G.S.px*.72-.24;G.shoot(.85);for(let i=0;i<22;i++)G.frame(.0167);0");
  pg.evaluate("window.V3=[[.2,1.6,3.0],[.1,.7,0],38];0");sn('G5.png')
  b.close()
