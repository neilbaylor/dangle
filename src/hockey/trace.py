import sys
from playwright.sync_api import sync_playwright
s=open('index.html').read().replace("window.G={S,","window.G={blade,poseGear,S,");open('dbgj.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgj.html#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;S.hand=1;let sd=9;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;G.reset();S.hold=true;for(let i=0;i<150&&S.phase=='skate';i++){const u=S.t*3.3;S.tx=Math.sin(u)*.6;S.ty=-.05;G.step(1/60);G.poseGear(1/60);if(i>60)out.push([i,'tx',S.tx.toFixed(2),'puck',(S.px-S.bx).toFixed(2),'ox',S.ox.toFixed(3),'side',S.side.toFixed(2),'face',S.face,'dm',S.dm,'heel',G.blade.position.x.toFixed(3),G.blade.position.z.toFixed(2)-0].join(' '))}return out}"""): print(l)
  b.close()
