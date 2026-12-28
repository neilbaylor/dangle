import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace("window.G={S,","window.G={poseGear,poseCam,poseGoalie,scene,cam,S,");open('dbg.html','w').write(s)
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded')
    print(f,pg.evaluate("""()=>{const S=G.S;S.user=true;G.reset();S.hold=true;for(let i=0;i<60;i++)G.step(.0167);G.frame(.0001);
     const gl=G.R.getContext();const o={};const T=(k,f,n)=>{for(let i=0;i<20;i++)f();const t=performance.now();for(let i=0;i<n;i++)f();o[k]=+((performance.now()-t)/n).toFixed(3)};
     T('gear',()=>G.poseGear(.0001),300);T('cam',()=>G.poseCam(),300);T('goalie',()=>G.poseGoalie(S.t),300);T('step',()=>{G.step(.00001)},300);
     // draw submission with drawing stubbed out: pure script cost
     const d=gl.drawElements,e=gl.drawElementsInstanced,a=gl.drawArrays;let calls=0;gl.drawElements=gl.drawElementsInstanced=gl.drawArrays=()=>{calls++};T('wholeFrameNoGPU',()=>G.frame(.0001),60);calls=0;G.frame(.0001);o.calls=calls;gl.drawElements=d;gl.drawElementsInstanced=e;gl.drawArrays=a;return JSON.stringify(o)}"""))
  b.close()
