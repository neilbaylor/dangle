from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':430,'height':760},device_scale_factor=2)
  pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  pg.add_style_tag(content='.hud,#hint{display:none!important}')
  for i,x in enumerate((-.66,-.33,0,.33,.66)):
    pg.evaluate(f"G.S.user=true;G.view('play');G.S.tx={x};for(let i=0;i<35;i++)G.step(.02)")
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.001);r()}))")
    pg.screenshot(path=f'h{i}.png',clip=dict(x=0,y=330,width=430,height=430))
  for i,o in enumerate(([2.55,.5],[1.5,.15],[-.9,.4])):
    pg.evaluate(f"G.view('gear');G.S.orb={o}");pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.001);r()}))")
    pg.screenshot(path=f'h{5+i}.png',clip=dict(x=0,y=150,width=430,height=430))
  b.close()
