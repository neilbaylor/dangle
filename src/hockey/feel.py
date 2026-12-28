# how the stick and puck answer the thumb: step moves, sweeps at 1-3 a second, pushes and pulls
import sys
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl}=G,out=[];G.R.render=()=>{};
const go=()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.hold=true;while(S.pz-gl.z>15)G.step(1/60)};
const step=(a,b,ya,yb)=>{go();S.tx=a;S.ty=ya;for(let i=0;i<50;i++)G.step(1/60);const x0=S.ox,p0=S.px-S.bx,y0=S.pf,O=[],P=[],Y=[];S.tx=b;S.ty=yb;for(let i=0;i<50;i++){G.step(1/60);O.push(S.ox);P.push(S.px-S.bx);Y.push(S.pf)}
 const f=(A,q0)=>{const e=A.slice(-10).reduce((a,b)=>a+b)/10,t=q=>{const k=A.findIndex(v=>(v-q0)/(e-q0)>=q);return k<0?'-':Math.round((k+1)*16.7)};let ov=0;for(const v of A)ov=Math.max(ov,(v-q0)/(e-q0)-1);return `from ${q0.toFixed(2)} to ${e.toFixed(2)}: 10% ${t(.1)} 50% ${t(.5)} 90% ${t(.9)} ms, over ${(ov*100).toFixed(0)}%`};
 return Math.abs(b-a)>.05?`blade ${f(O,x0)} | puck ${f(P,p0)}`:`puck forward ${f(Y,y0)}`};
out.push('left to right  '+step(-.45,.45,0,0));out.push('right to left  '+step(.45,-.45,0,0));out.push('short right     '+step(-.1,.2,0,0));out.push('short left      '+step(.2,-.1,0,0));out.push('pull back      '+step(.1,.1,.2,-.3));out.push('push out       '+step(.1,.1,-.2,.3));
for(const hz of[1,1.7,2.5,3.3]){go();let N=Math.round(180),T=[],O=[],P=[],free=0;for(let i=0;i<N;i++){S.tx=.45*Math.sin(i/60*hz*6.283);G.step(1/60);if(S.phase!='skate')break;if(i>40){T.push(S.tx);O.push(S.ox);P.push(S.px-S.bx);free+=!!S.free}}
 const amp=A=>{let a=0,b=0;A.forEach((v,i)=>{a+=v*Math.sin((i+41)/60*hz*6.283);b+=v*Math.cos((i+41)/60*hz*6.283)});return[2*Math.hypot(a,b)/A.length,-Math.atan2(b,a)/6.283/hz*1000]};const m=A=>{const[a,l]=amp(A);return `reach ${(a/.45*100).toFixed(0)}% lag ${l.toFixed(0)}ms`};out.push(hz+' a second: blade '+m(O)+' | puck '+m(P)+' | puck off the blade '+(100*free/T.length).toFixed(0)+'% of the time')}
return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':200,'height':390});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');print('==',f);print(pg.evaluate(J));pg.close()
  b.close()
