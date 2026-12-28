from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for n,w,h in(('ph',390,760),('wide',1100,640)):
    pg=b.new_page(viewport={'width':w,'height':h})
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
    # real pointer input: drag, release -> shot counted
    for k,j in (('a',"for(let i=0;i<42;i++)G.step(.033);G.frame(.033);0"),('b',"for(let i=0;i<300&&G.S.phase!='goal';i++)G.step(.033);for(let i=0;i<4;i++)G.step(.033);G.frame(.02);0"),('c',"G.view('goalie');for(let i=0;i<9;i++)G.step(.033);document.getElementById('hand').click();G.frame(.03);0"),('d',"G.view('gear');G.frame(.03);0")):
      pg.evaluate(j);
      pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.001);r()}))");pg.screenshot(path=f'{n}_{k}.png')
    pg.evaluate("G.view('play')");pg.mouse.move(w/2,h*.6);pg.mouse.down();pg.mouse.move(w/2-70,h*.6,steps=4);pg.evaluate("for(let i=0;i<20;i++)G.step(.03)");
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.001);r()}))");pg.screenshot(path=f'{n}_e.png')
    pg.mouse.up();print(n,pg.evaluate("[G.S.phase,G.S.px,G.S.shots,document.getElementById('score').innerText]"))
  b.close()
