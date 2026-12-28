from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':700},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#hint,#bot{display:none!important}')
  # thumb gesture: reach out to the forehand, then pull down and in over about 0.4 s
  pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>8.2)G.step(.0167);G.S.tx=-.62;G.S.ty=.3;for(let i=0;i<20;i++)G.step(.0167)")
  k=0
  for i in range(7):
    pg.evaluate(f"for(let n=0;n<4;n++){{const a=Math.min(1,({k}+n)/24);G.S.tx=-.62+.92*a;G.S.ty=Math.min(G.S.ty,.3-.85*a);G.frame(.0167)}}");k+=4
    print(pg.evaluate("[G.S.dm,+(G.S.px-G.S.bx).toFixed(2),+G.S.pf.toFixed(2),+G.S.td.toFixed(2),+(G.S.pz-G.gl.z).toFixed(1),+G.gl.x.toFixed(2),+G.gl.bite.toFixed(2)]"))
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.screenshot(path=f'td{i}.png')
  pg.evaluate("G.shoot(.6);while(G.S.phase=='shot')G.step(.0167)");print(pg.evaluate("[G.S.phase,document.getElementById('call').textContent]"))
  print('demo',pg.evaluate("()=>{const S=G.S,e={};S.user=false;for(let k=0;k<20;k++){G.reset();let n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<900)G.step(.0167);const w=S.phase+(S.dragged?' drag':'');e[w]=(e[w]||0)+1}return JSON.stringify(e)}"))
  b.close()
