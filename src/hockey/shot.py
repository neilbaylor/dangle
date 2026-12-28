import asyncio,sys
from playwright.sync_api import sync_playwright
J={
'far':"G.S.user=false;for(let i=0;i<25;i++)G.step(.033);G.frame(.033)",
'mid':"for(let i=0;i<200&&G.S.pz-G.gl.z>3.6;i++)G.frame.length,G.step(.033);G.frame(.033)",
'bite':"for(let i=0;i<200&&G.S.pz-G.gl.z>2.2;i++)G.step(.033);G.frame(.033)",
'goal':"for(let i=0;i<200&&G.S.phase in{skate:1,shot:1};i++)G.step(.033);for(let i=0;i<5;i++)G.step(.033);G.frame(.033)",
'goalie':"G.view('goalie');for(let i=0;i<30;i++)G.step(.033);G.frame(.033)",
'gear':"G.view('gear');for(let i=0;i<10;i++)G.step(.033);G.frame(.033)"}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760})
  pg.on('console',lambda m:print(m.text)); pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  for k,j in J.items():
    pg.evaluate(j+";0"); 
    d=pg.evaluate("()=>{G.frame(.001);return G.R.domElement.toDataURL('image/jpeg',.9)}")
    pg.wait_for_timeout(50); pg.screenshot(path=k+'.png'); 
    import base64;open(k+'.jpg','wb').write(base64.b64decode(d.split(',')[1]))
    print(k,pg.evaluate("[G.S.phase,G.S.px,G.S.pz,G.gl.x,G.gl.d,G.R.info.render.calls,G.R.info.render.triangles]"))
  b.close()
