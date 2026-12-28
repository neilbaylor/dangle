from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const S=G.S,o={};S.user=true;for(const hz of[60,120,30]){const h=1/hz;let first=[],reach=[],free=0,tot=0,mx=0;
   for(let n=0;n<12;n++){G.reset();S.hold=true;S.tx=-.5;for(let t=0;t<.7+n*.02;t+=h)G.step(h);S.tx=.5;let f=0,r=0;for(let t=0;t<.7;t+=h){const a=S.px-S.bx;G.step(h);const q=S.px-S.bx;tot++;if(S.free)free++;mx=Math.max(mx,Math.abs(q-S.ox));if(!f&&S.pv>2.5)f=t;if(!r&&q>.4)r=t}first.push(f);reach.push(r)}
   const av=a=>+(a.reduce((x,y)=>x+y)/a.length*1000).toFixed(0);o[hz]={tap_ms:av(first),arrive_ms:av(reach),free:+(free/tot).toFixed(2),gap:+mx.toFixed(2)}}return JSON.stringify(o)}"""))
  b.close()
