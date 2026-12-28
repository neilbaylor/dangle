# where the drawing time goes in the software renderer: hides one thing at a time and sees what it saves: cost.py FILE [GAP] [WIDTH OF THE SCREEN PIXELS]
# (the vertex share shows with a tiny picture: run again with 0.1)
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];gap=float(sys.argv[2]) if len(sys.argv)>2 else 6;dpr=float(sys.argv[3]) if len(sys.argv)>3 else 1
s=open(f).read().replace("window.G={S,","window.G={cam,ice,crowd,stands,glass,net,rig,lower,puck,goalie:G,shade,trM,snowM,crumb,contact,world,scene,Q,far,S,");open('dbgc.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgc.html#still',wait_until='domcontentloaded')
  r=pg.evaluate("""([gap,dpr])=>{const {S,gl,R}=G,g=R.getContext(),px=new Uint8Array(4);let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.hold=true;S.tx=.3;
   R.setPixelRatio(dpr);window.dispatchEvent(new Event('resize'));
   const r0=R.render;R.render=()=>{};while(S.pz-gl.z>gap)G.frame(1/60);R.render=r0;G.frame(1e-6);
   const T=()=>{g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);const t=performance.now();for(let i=0;i<3;i++)G.frame(1e-6);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);return (performance.now()-t)/3};
   const off=o=>()=>{const p=o.parent,i=p.children.indexOf(o);p.children.splice(i,1);return ()=>p.children.splice(i,0,o)};
   const nr=q=>()=>{R.render=(s,c)=>{const m=!!R.getRenderTarget();if(q=='mirror'?m:!m)return;r0.call(R,s,c)};return ()=>R.render=r0};
   const C={nothing:()=>()=>{},mirror:nr('mirror'),main_and_shadow:nr('main'),shadow:()=>{R.shadowMap.enabled=false;return()=>R.shadowMap.enabled=true},ink:()=>{G.cam.layers.disable(1);const e=G.cam.layers.enable;G.cam.layers.enable=()=>{};return()=>{G.cam.layers.enable=e;e.call(G.cam.layers,1)}}};
   for(const k of ['ice','crowd','stands','glass','net','rig','lower','goalie','shade','trM','snowM','crumb'])C[k]=off(G[k]);
   const B={};for(let r=0;r<5;r++)for(const k in C){const u=C[k]();const t=T();u();B[k]=Math.min(B[k]??1e9,t)}
   return ['full '+B.nothing.toFixed(1)+' ms',...Object.keys(B).slice(1).map(k=>k+' '+(B.nothing-B[k]).toFixed(1))].join(' | ')}""",[gap,dpr])
  print(f,'gap',gap,'dpr',dpr,r);b.close()
import os;os.remove('dbgc.html')
