from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760})
  s=open('index.html').read().replace("window.G={S,","window.G={thin,light,S,");open('dbgt.html','w').write(s)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgt.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("()=>{G.frame(1/60);const t=performance.now();const r=G.light.map(([g,a])=>[a.count/3,...[.012,.016,.02,.026].map(c=>G.thin(g,c).count/3)].join(' '));return r.join('\\n')+'\\nms '+(performance.now()-t)}"));b.close()
