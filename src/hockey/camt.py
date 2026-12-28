import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in('v22.html','index.html'):
    open('dbg.html','w').write(open(f).read().replace("window.G={S,","window.G={cam,T,poseCam,S,"))
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded')
    print(f,pg.evaluate("""()=>{let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const S=G.S,o={};S.user=true;const go=n=>{S.hand=n%2?1:-1;G.reset();S.hold=true;S.tx=(n%13-6)*.1;let k=0;while(S.phase=='skate'&&S.pz-G.gl.z>1.6+n%6*.8)G.step(.0167);G.shoot((n%7)/6);while(S.phase=='shot'&&k++<400)G.step(.0167);for(let i=0;i<75;i++){G.step(.0167);G.poseCam()}};window.go=go;
     for(let n=0;n<150;n++){go(n);G.cam.updateMatrixWorld();const q=(x,y,z)=>{const v=new G.T.Vector3(x,y,z).project(G.cam);return v.z<1&&Math.abs(v.x)<1&&Math.abs(v.y)<1},e=o[S.phase]=o[S.phase]||{n:0,goalieWhole:0,goalieMid:0,puck:0};e.n++;const g=G.gl;e.goalieMid+=q(g.x,.8,g.z);e.goalieWhole+=q(g.x-.42,.8,g.z)&&q(g.x+.42,.8,g.z);e.puck+=q(S.px,S.py,S.pz)}return JSON.stringify(o)}"""))
  for i,n in enumerate((3,10,16,24,29,37)):
    pg.evaluate(f"go({n});0");pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.00001);r()}))");pg.wait_for_timeout(300);pg.screenshot(path=f'c{i}.png')
  b.close()
