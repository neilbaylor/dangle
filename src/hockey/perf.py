import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    pg.goto(f'file:///home/claude/hockey/{f}#still',wait_until='domcontentloaded')
    print(f,pg.evaluate("""()=>{const S=G.S,R=G.R;S.user=true;G.reset();S.hold=true;for(let i=0;i<60;i++)G.step(.0167);
     const real=R.render.bind(R);let tri=0,calls=0,passes=0;R.info.autoReset=false;R.info.reset();G.frame(.0167);tri=R.info.render.triangles;calls=R.info.render.calls;R.info.autoReset=true;
     const gl=R.getContext(),px=new Uint8Array(4);let t=performance.now();for(let i=0;i<12;i++){G.frame(.001);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)}const full=(performance.now()-t)/12;
     R.render=()=>{};t=performance.now();for(let i=0;i<200;i++){S.tx=Math.sin(i*.2)*.5;G.frame(.001)}const js=(performance.now()-t)/200;R.render=real;
     return {trianglesPerFrame:tri,draws:calls,softwareRender_ms:+full.toFixed(0),ourJS_ms:+js.toFixed(2)}}"""))
    pg.close()
  b.close()
