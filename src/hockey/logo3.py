from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=4);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  pg.evaluate("G.R.setPixelRatio(3);dispatchEvent(new Event('resize'));0")
  import sys;R=sys.argv[1]=="R";H=((-1,"#hR"),) if R else ((1,"#hL"),);k=2 if R else 0
  for h,btn in H:
    pg.evaluate("G.S.user=false;G.reset();0");pg.evaluate(f"document.querySelector('{btn}').click()")
    for tx in(-.55,.66):
      pg.evaluate(f"G.S.user=true;G.reset();G.S.hold=true;for(let i=0;i<50;i++)G.frame(.0167);G.S.tx={tx*h};for(let i=0;i<26;i++)G.frame(.0167);0")
      pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.0001);r()}))")
      x0=[85,250,215,50][k]
      pg.screenshot(path=f'lg{k}.png',clip={'x':x0,'y':490,'width':90,'height':90});k+=1
  b.close()
