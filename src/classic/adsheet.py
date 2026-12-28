from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':1100,'height':640},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  s=open('index.html').read();i=s.index("SCRIPT = '");s=s.replace("    paint();\n    // walk the boards","    paint();window.AD=t.image;\n    // walk the boards");assert 'window.AD' in s;open('dbgad.html','w').write(s)
  pg.goto('file:///home/claude/classic/dbgad.html#still',wait_until='domcontentloaded')
  import base64;open('/tmp/m2/ads.jpg','wb').write(base64.b64decode(pg.evaluate("AD.toDataURL('image/jpeg',.9)").split(',')[1]));b.close()
