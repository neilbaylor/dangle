from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':700});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const S=G.S,c={};S.user=true;for(let n=0;n<140;n++){G.reset();S.hold=true;S.tx=(n%13-6)*.1;let k=0;while(S.pz-G.gl.z>2+n%6)G.step(.0167);G.shoot((n%7)/6);while(S.phase!='skate'&&k++<900)G.step(.0167);const w=document.getElementById('call').textContent;c[w]=(c[w]||0)+1}return JSON.stringify(c)}"""))
  pg.evaluate("G.reset();G.S.hold=true;G.S.tx=.45;while(G.S.pz-G.gl.z>4)G.step(.0167);G.shoot(.8);while(G.S.phase=='shot')G.step(.0167);for(let i=0;i<5;i++)G.step(.0167)")
  for i,n in enumerate((0,45,30)):
    pg.evaluate(f"for(let i=0;i<{n};i++)G.step(.0167)");pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.0001);r()}))");pg.wait_for_timeout(250);pg.screenshot(path=f'f{i}.png')
  print(pg.evaluate("[G.gl.caught,G.R.info.render.calls,G.R.info.render.triangles]"))
  b.close()
