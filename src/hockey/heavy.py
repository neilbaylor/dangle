# time to draw a frame (software GPU) + script time, by phase, for several versions
import sys,re
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read();
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    if f in('v31.html','v32.html','v34.html','v35.html','v36.html','v37.html'): pg.route('**/gloves.js',lambda r:r.fulfill(path='/tmp/gold.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
    print(f.ljust(12),pg.evaluate("""()=>{const {S,gl}=G;let sd=9;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;const g=G.R.getContext(),px=new Uint8Array(4);const T={},J={};const add=(o,k,v)=>(o[k]??=[]).push(v);
     for(let r=0;r<2;r++){G.reset();S.hold=true;let n=0,post=0;while(post<55&&n++<420){if(S.phase=='skate'){const u=S.t*4;S.tx=Math.sin(u)*.55;if(S.pz-gl.z<4.2)G.shoot(.5)}else post++;const far=S.bz-gl.z;const meas=(S.phase!='skate'&&post%5==0)||(S.phase=='skate'&&n%16==0);const t0=performance.now();if(meas){G.frame(1/60);const t1=performance.now();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);const t2=performance.now();const k=S.phase=='skate'?(far>12?'far':'near'):post<20?'shot':'stop';add(T,k,t2-t0);add(J,k,t1-t0)}else{G.step(1/60)}}}
     const m=a=>{a.sort((x,y)=>x-y);return a[a.length>>1].toFixed(0)};return Object.keys(T).map(k=>k+' '+m(T[k])+'ms').join('  ')+'   tris '+G.R.info.render.triangles}"""));pg.close()
  b.close()
