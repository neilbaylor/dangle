from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':700},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const S=G.S,o={};S.user=true;for(const h of[1,-1]){S.hand=h;const e={};for(let n=0;n<40;n++){G.reset();S.hold=true;const at=7+n%4*.7,T=.3+n%5*.05;while(S.phase=='skate'&&S.pz-G.gl.z>at){S.tx=-.6*h;S.ty=.3;G.step(.0167)}let a=0;while(S.phase=='skate'&&a<T+.05){a+=.0167;const k=Math.min(1,a/T);S.tx=(-.6+.85*k)*h;S.ty=Math.min(S.ty,.3-.86*k);G.step(.0167)}if(S.phase=='skate')G.shoot(n%5/5);while(S.phase=='shot')G.step(.0167);const w=S.phase+(S.dragged?' toe drag':'');e[w]=(e[w]||0)+1}o[h>0?'left shot':'right shot']=e}
   // sideways swipes with a little downward drift must not count
   let bad=0;S.hand=1;for(let n=0;n<30;n++){G.reset();S.hold=true;for(let i=0;i<70;i++){S.tx=.6*Math.sin(i*.16+n);S.ty=Math.max(-.5,S.ty-.012*Math.abs(Math.cos(i*.16+n)));G.step(.0167)}if(S.dragged)bad++}o.falseToeDrags=bad+'/30';return JSON.stringify(o)}"""))
  pg.evaluate("document.getElementById('hint').style.opacity=0")
  # real finger path on a right-handed shooter
  pg.click('#hand');pg.mouse.move(180,380);pg.mouse.down();pg.mouse.move(290,350,steps=4);pg.evaluate("while(G.S.pz-G.gl.z>8)G.step(.0167)")
  for i in range(10): pg.mouse.move(290-11*i,350+15*i);pg.evaluate("G.step(.0167);G.step(.0167)")
  print(pg.evaluate("[G.S.dm,G.S.td,G.S.pf]"));pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.screenshot(path='r0.png')
  pg.mouse.up();pg.evaluate("while(G.S.phase=='shot')G.step(.0167);for(let i=0;i<34;i++)G.frame(.0167)");pg.wait_for_timeout(300);pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.screenshot(path='r1.png');print(pg.inner_text('#score'),pg.inner_text('#call'))
  b.close()
