import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info','--js-flags=--expose-gc'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    pg.goto(f'file:///home/claude/hockey/{f}#still',wait_until='domcontentloaded')
    print(f,pg.evaluate("""()=>{const S=G.S,R=G.R;S.user=true;R.render=()=>{};const m=()=>performance.memory.usedJSHeapSize,run=n=>{for(let i=0;i<n;i++){if(S.phase=='skate'&&S.pz-G.gl.z<3)G.reset();S.hold=true;S.tx=Math.sin(i*.1)*.5;G.frame(.0167)}};run(200);const o=[];for(let k=0;k<5;k++){gc();const a=m();run(60);o.push((m()-a)/60/1024)}return 'KB of garbage per frame: '+o.map(v=>v.toFixed(0)).join(' ')}"""))
    pg.close()
  b.close()
