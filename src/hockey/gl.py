from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':520,'height':640},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.hud,#hint{display:none!important}')
  snap=lambda n:(pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.001);r()}))"),pg.screenshot(path=n))
  for i,(t,o) in enumerate(((.8,[.35,.1]),(.8,[-.9,.2]),(2.9,[.2,.15]),(6.0,[-.3,.15]))):
    pg.evaluate(f"G.view('goalie');G.S.orb={o};G.S.t={t}-.6;for(let i=0;i<60;i++)G.frame.length,G.step(.01)");
    pg.evaluate("()=>{for(let i=0;i<12;i++)G.frame(.0001*(i+1))}");snap(f'g{i}.png')
  b.close()
