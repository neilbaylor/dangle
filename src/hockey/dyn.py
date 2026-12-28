from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':700},device_scale_factor=1.3);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#hint,#bot{display:none!important}')
  snap=lambda n,c=None:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))"),pg.screenshot(path=n,clip=c))
  C=dict(x=0,y=330,width=390,height=300)
  # one hard pull from left to right, frame by frame: thumb, blade, puck
  pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;G.S.tx=-.5;for(let i=0;i<50;i++)G.step(.0167);G.S.tx=.5")
  log=[]
  for i in range(9):
    pg.evaluate("G.frame(.0167);G.frame(.0167)")
    log.append(pg.evaluate("[G.S.dm,+(G.S.px-G.S.bx).toFixed(2),+G.S.ox.toFixed(2),+G.S.side.toFixed(1),+(G.S.pv).toFixed(1),G.S.free]"));snap(f'd{i}.png',C)
  print(log)
  print('idle',pg.evaluate("()=>{const o=[];G.reset();G.S.hold=true;G.S.tx=.66;for(let i=0;i<70;i++){G.step(.0167);if(i>10&&i%3==0)o.push(G.S.dm[0]+(G.S.px-G.S.bx).toFixed(2)+'/'+G.S.ox.toFixed(2)+'/'+G.S.side.toFixed(1))}return o.join(' ')}"))
  pg.evaluate("G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>8.5)G.step(.0167);G.S.tx=-.66;let k=0;while(G.gl.bite<=0&&k++<60)G.step(.0167);G.S.tx=.66;for(let i=0;i<20;i++)G.step(.0167);G.shoot(.4)")
  pg.evaluate("while(!(G.S.sk0>0))G.frame(.0167)")
  for i,n in enumerate((2,5,6,6,8,40)):
    pg.evaluate(f"for(let i=0;i<{n};i++)G.frame(.0167)");print(pg.evaluate("[G.S.phase,+G.S.bz.toFixed(2),+G.S.v.toFixed(1),+G.S.by.toFixed(2),+G.S.skid.toFixed(2)]"));snap(f't{i}.png')
  print(pg.evaluate("[G.R.info.render.calls,G.R.info.render.triangles]"))
  b.close()
