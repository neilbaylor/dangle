from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/classic/index.html#still',wait_until='domcontentloaded')
  F=lambda n:pg.evaluate(f"for(let i=0;i<{n};i++)G.step(.0167);0");q=lambda t:print(t,pg.evaluate("[G.S.phase,'puck z '+G.S.pz.toFixed(1),'shots '+G.S.shots]"))
  def drag():
    pg.mouse.move(180,480);pg.mouse.down();F(5);pg.mouse.move(260,470,steps=3);F(5)
  drag();pg.mouse.up();q('release at start');F(30);drag();pg.mouse.up();q('release again before line');
  pg.evaluate("while(G.S.pz>17.7)G.step(.0167)");q('at line');F(4);drag();pg.mouse.up();q('release past line')
  b.close()
