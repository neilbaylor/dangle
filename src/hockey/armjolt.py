# armjolt.py OLD NEW...: elbows, wrists, gloves and cuffs filmed frame by frame (whole frames, 60 a second) through dekes, drags, shots, the stop and the pickup, both hands.
# For each file and film: the largest jump (change of step from one frame to the next, mm) of the elbow, wrist and shoulder of each arm, the largest turn of each glove and cuff in one frame (deg), the largest wrist bend and the straightest elbow.
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
J="""([h,film])=>{const {S,gl,gTop,gLow}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=h;G.R.render=()=>{};G.reset();S.ts=1;S.hold=true;S.tx=0;S.ty=0;const L=[];
const rec=()=>{const r=[];for(const g of [gTop,gLow]){const [s,e,w,x]=g.arm,o=S.bx*h;for(const p of [e,w,s])r.push(p.x-o,p.y,p.z-S.bz);const a=g.h.matrix.elements,b=g.c.matrix.elements,q=(m,i)=>{const l=Math.hypot(m[i],m[i+1],m[i+2]);return [m[i]/l,m[i+1]/l,m[i+2]/l]};r.push(...q(a,0),...q(a,8),...q(b,0),...q(b,8));const f=e.clone().sub(w).normalize(),u=s.clone().sub(e).normalize();r.push(Math.acos(Math.max(-1,Math.min(1,f.dot(x.clone().normalize()))))*57.3,Math.acos(Math.max(-1,Math.min(1,-f.dot(u))))*57.3)}L.push(r)};
const f=(x,y)=>{if(S.phase=='skate'){S.tx=x*h;S.ty=y}G.frame(1/60);rec()};
const F={rush:()=>{for(let n=0;n<150;n++)f(.62*Math.sin(n*.12),0)},quick:()=>{for(let n=0;n<150;n++)f(.5*Math.sign(Math.sin(n*.2)),0)},circle:()=>{for(let n=0;n<150;n++)f(.5*Math.sin(n*.1),.4*Math.cos(n*.1))},
drag:()=>{for(let n=0;n<60;n++)f(-.6,.3);for(let n=0;n<40;n++)f(Math.min(.3,-.6+.9*n/24),Math.max(-.65,.3-.95*n/24));for(let n=0;n<30;n++)f(.1,0)},
shot:()=>{for(let n=0;n<90;n++)f(.1,0);L.length=0;G.shoot(.5,0);for(let n=0;n<110;n++)f(0,0)},bshot:()=>{for(let n=0;n<50;n++)f(-.5,0);for(let n=0;n<50;n++)f(.62,0);L.length=0;G.shoot(.8,0);for(let n=0;n<110;n++)f(0,0)},
pick:()=>{S.user=true;G.reset();S.wait=true;S.ts=1;S._ts=0;G.takeOver();S.hold=true;for(let n=0;n<170;n++){if(S.pre<.55&&n%2==0){S.tx=.6*h*Math.sin(n*.15);S.pa=1}G.frame(1/60);if(S.pre<.5)rec()}}};
F[film]();const o=[];for(const k of [0,1]){const b=k*23,ac=i=>{let m=0;for(let n=2;n<L.length;n++)m=Math.max(m,Math.hypot(...[0,1,2].map(j=>L[n][b+i+j]-2*L[n-1][b+i+j]+L[n-2][b+i+j])));return (m*1000).toFixed(0)},tn=i=>{let m=0;for(let n=1;n<L.length;n++)m=Math.max(m,Math.acos(Math.min(1,[0,1,2].reduce((a,j)=>a+L[n][b+i+j]*L[n-1][b+i+j],0)))*57.3);return m.toFixed(0)},mx=i=>Math.max(...L.map(l=>l[b+i])).toFixed(0);
 o.push(`${k?'low':'top'}: elbow ${ac(0)} wrist ${ac(3)} shoulder ${ac(6)} mm, glove turns ${tn(9)}/${tn(12)} cuff ${tn(15)}/${tn(18)} deg, wrist bend to ${mx(21)}, elbow open to ${mx(22)}`)}return o.join(' | ')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    src=os.path.abspath(f);dn=f'{os.path.dirname(src)}/dbgaj{os.getpid()}.html';open(dn,'w').write(open(src).read().replace('window.G={S,','window.G={cam,T,gTop,gLow,stickM,sleeves,blade,takeOver,S,'))
    try:
      for film in('rush','quick','circle','drag','shot','bshot','pick'):
        for h in(1,-1):
          pg=b.new_page(viewport={'width':195,'height':422});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
          pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000)
          r=pg.evaluate(J,[h,film]);pg.close()
          if h==1:first=r
        print(f"{os.path.basename(f):14s} {film:6s} {first}"+('' if r==first else '\n     right hand differs: '+r))
    finally: os.remove(dn)
  b.close()
