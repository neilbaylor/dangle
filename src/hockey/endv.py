import sys,subprocess
from playwright.sync_api import sync_playwright
f,out=sys.argv[1],sys.argv[2]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.7);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:400]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
  pg.evaluate("sd=>{Math.random=()=>(sd=sd*16807%2147483647)/2147483647}",11)
  fs=[]
  for i,(fl,n) in enumerate([(.6,22),(.1,40),(.9,30)]):
    pg.evaluate(f"()=>{{const S=G.S,gl=G.gl;S.user=true;S.hand=1;G.R.setPixelRatio(.2);G.reset();S.hold=true;S.tx={-.4 if i!=1 else .4};while(S.pz-gl.z>5)G.frame(1/60);if({i}==2)gl.bite=.9,gl.bt=.1,gl.dir=1;G.shoot({fl});if({i}==2){{gl.x=.9;gl.z=1;S.shot.b.x=-.6;S.shot.b.y=.9;gl.bite=9;gl.bt=0}}while(S.phase=='shot')G.frame(1/60);for(let k=0;k<{n};k++)G.frame(1/60);G.R.setPixelRatio(1.7)}}")
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(1e-5);r()}))");fn=f'ev{i}.png';pg.screenshot(path=fn);fs.append(fn)
  b.close()
subprocess.run(['montage',*fs,'-tile','3x','-geometry','+4+4',out])
