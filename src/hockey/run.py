from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  snap=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.001);r()}))"),pg.screenshot(path=n))
  # speed log + demo outcomes
  print(pg.evaluate("()=>{const S=G.S,o=[],e={};for(let k=0;k<20;k++){G.reset();let n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<900)G.step(.0167);e[S.phase]=(e[S.phase]||0)+1}S.user=true;G.reset();S.hold=true;let t=0;while(S.phase=='skate'){G.step(.0167);t+=.0167;if(Math.abs(t%.25)<.0168)o.push([t.toFixed(2),S.v.toFixed(1),(S.pz-G.gl.z).toFixed(1),S.ts.toFixed(2)].join('/'))}S.user=false;return [JSON.stringify(e),o.join('  ')]}"))
  pg.evaluate("G.reset()")
  pg.evaluate("while(G.S.pz-G.gl.z>7)G.step(.0167)");snap('r0.png')
  pg.evaluate("while(G.S.phase=='skate')G.step(.0167)");snap('r1.png')
  for i,n in enumerate((8,14,20,40)):
    pg.evaluate(f"for(let i=0;i<{n};i++)G.step(.0167)");print(pg.evaluate("[G.S.phase,G.S.bx,G.S.bz,G.S.by,G.gl.x]"));snap(f'r{i+2}.png')
  b.close()
