from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':320,'height':560},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html',wait_until='domcontentloaded')
  sz=lambda:pg.evaluate("[document.getElementById('c').width,document.getElementById('c').height]")
  print(sz());pg.wait_for_timeout(60000);print(sz());pg.screenshot(path='live.png')
  pg.mouse.move(150,380);pg.mouse.down();pg.mouse.move(200,370,steps=3);pg.wait_for_timeout(1500);pg.mouse.up();pg.wait_for_timeout(1500);print(pg.inner_text('#score'));
  b.close()
