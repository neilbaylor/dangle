# is the game the same at any frame rate? the same thumb gesture (by the clock) at 30, 60, 90, 120 against a 240 reference: biggest difference in puck, blade, body, head, turn, sampled every 1/30 s: fpsdiff.py FILE...
import sys
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl}=G,out=[];G.R.render=()=>{};Math.random=()=>.5;
const GES={side:t=>[Math.sin(t*5.4)*.6,0,0],quick:t=>[Math.sin(t*10)*.5,0,0],snap:t=>[(t*2.5|0)%2?.55:-.55,0,0],wide:t=>[t<1.2?.2:.66,0,0],cutback:t=>[t<1?0:t<2.3?.66:-.66,0,0],drag:(t,h)=>{const u=(t+.4)%1.6;return u<.5?[-.62*h,.3,0]:u<.9?[(-.62+.92*(u-.5)/.4)*h,.3-(u-.5)/.4,0]:[.3*h,-.05,0]},
 shotfar:t=>[.3,0,t>1.9],shotnear:t=>[Math.sin(t*4)*.4,0,t>2.75],dekeshot:t=>[t<2.2?-.4:t<2.45?.6:-.6,0,t>2.7]};
const K=['puck x','puck fwd','blade x','body x','body z','turn','head y','head roll','puck (shot) x','puck (shot) y'];
for(const g in GES){const R={};for(const fps of[240,30,60,90,120]){const dt=1/fps;S.user=true;S.hand=1;G.reset();S.tx=S.ty=0;for(let i=0;i<50;i++)G.frame(1/60);G.reset();S.hold=true;gl.mem.length=0;gl.spots.length=0;gl.lean=0;const A=[];let shot=0,res='';
  for(let i=0;i<fps*(g.includes('shot')?4.2:2.4);i++){const t=i*dt,[x,y,sh]=GES[g](t,1);if(S.phase=='skate'){S.tx=x;S.ty=y;if(sh)G.shoot(.6,g=='shotfar'?.8:0)}S.dt=dt;G.frame(dt);
   if((i+1)%(fps/30)==0)A.push([S.phase=='skate'?S.px-S.bx:0,S.phase=='skate'?S.pf:0,S.phase=='skate'?S.fx:0,S.bx,S.bz,arc.a,cam.position.y,cam.rotation.z,S.phase=='shot'?S.px:0,S.phase=='shot'?S.py:0,S.phase])}
  R[fps]=A}
 const ref=R[240];let line=g.padEnd(9);for(const fps of[30,60,90,120]){const m=K.map(()=>0);let ph=0;R[fps].forEach((a,i)=>{if(a[10]!=ref[i][10])ph++;else a.slice(0,10).forEach((v,k)=>m[k]=Math.max(m[k],Math.abs(v-ref[i][k])))});
  line+=' | '+fps+': '+K.map((k,i)=>m[i]>(i==5?.01:i==7?.004:.03)?k+' '+m[i].toFixed(i==5||i==7?3:2):'').filter(Boolean).join(', ')+(ph?' ['+ph+' samples in another phase]':'')+(m.every((v,i)=>v<=(i==5?.01:i==7?.004:.03))&&!ph?'same':'')}
 out.push(line)}
return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.cam=cam;window.arc=arc;window.G={S,');open('dbgfd.html','w').write(s)
    pg=b.new_page(viewport={'width':200,'height':390});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgfd.html#still',wait_until='domcontentloaded');print('=====',f);print(pg.evaluate(J));pg.close()
  b.close()
import os;os.remove('dbgfd.html')
