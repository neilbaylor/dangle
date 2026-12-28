from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.4);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  s=open('index.html').read().replace("window.G={S,","window.G={call,screen,finish,S,");open('dbg.html','w').write(s)
  pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded')
  dr=lambda:pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))")
  pg.evaluate("for(let i=0;i<40;i++)G.step(.0167);0");dr();pg.wait_for_timeout(400);pg.screenshot(path='c0.png')
  pg.click('#hR');pg.wait_for_timeout(70);pg.screenshot(path='c1.png')
  pg.evaluate("G.S.user=true;G.screen('wait');0")
  for i,(a,c) in enumerate((('Goal!','Beat him clean'),('Save','Glove'),('No goal','Wide'))):
    pg.evaluate(f"G.call('{a}','{c}')")
    pg.wait_for_timeout(950);pg.evaluate("document.getAnimations().forEach(a=>{if(a.animationName!='beat')a.finish()})");pg.screenshot(path=f'c{i+2}.png')
  pg.evaluate("G.call('Goal!','x');document.getAnimations().forEach(a=>{a.pause();a.currentTime=190})");pg.screenshot(path='c5.png')
  b.close()
