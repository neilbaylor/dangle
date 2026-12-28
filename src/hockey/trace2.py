import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(f).read().replace("window.G={S,","window.G={poseGear,S,");open('dbgt.html','w').write(s)
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgt.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;const o=[];
   const R=(nm,fn,N,every)=>{G.reset();S.hold=true;while(S.pz-gl.z>9.5)G.step(1/60);o.push('== '+nm);let ly=1e9,m=1e9;for(let i=0;i<N;i++){const[x,y]=fn(i);S.tx=x;if(y!==ly)S.ty=ly=y;G.step(1/60);G.poseGear(1/60);if(i%every==0)o.push([i,S.dm,'t',x.toFixed(2)+','+S.ty.toFixed(2),'puck',(S.px-S.bx).toFixed(2)+','+S.pf.toFixed(2),'blade',S.ox.toFixed(2)+','+S.oy.toFixed(2),'v',(S.pv).toFixed(1),'td',S.td.toFixed(2),'aim',(S.aim??0).toFixed(2),S.free?'free':''].join(' '))}};
   R('drag',n=>n<20?[-.62,.3]:n<44?[-.62+.92*(n-20)/24,.3-1*(n-20)/24]:[.3,-.05],64,3);R('snap',n=>[(n/16|0)%2?.6:-.6,0],50,2);
   // response: how long to get the puck across, and overshoot
   for(const hz of[30,60,120]){G.reset();while(S.pz-gl.z>21)G.step(1/hz);S.tx=-.5;for(let i=0;i<hz;i++)G.step(1/hz);S.tx=.5;let t=0,a=0,mx=0;for(let i=0;i<hz;i++){G.step(1/hz);t+=1/hz;const p=S.px-S.bx;if(!a&&p>.4)a=t;mx=Math.max(mx,p)}o.push(hz+' fps: across in '+a.toFixed(3)+' s, furthest '+mx.toFixed(2))}
   return o.join('\\n')}"""))
  b.close()
