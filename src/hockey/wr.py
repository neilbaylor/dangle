# wrist bend / elbow angle / frame-to-frame turn over many simulated rushes: wr.py file [variants file]
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];V=[l for l in open(sys.argv[2]).read().split('\n') if l.strip()] if len(sys.argv)>2 else ['0']
s=open(f).read().replace("window.G={S,","window.G={cam,T,gTop,gLow,poseGear,poseCam,poseGoalie,S,");open('dbgw.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgw.html#still',wait_until='domcontentloaded')
  pg.evaluate("window.D0=Object.keys(window)")
  for v in V:
    print(v);print(pg.evaluate("v=>{for(const k of ['TB','TP','TR','BB','BP','BR_','LM','LW','CX','CK'])delete window[k];(0,eval)(v);const {S,gl,T}=G,dt=1/60;S.user=true;let sd=9;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const W=[[],[]],E=[[],[]],U=[[],[]],C=[[],[]];for(let n=0;n<14;n++){S.hand=1;G.reset();S.hold=true;let i=0,end=0,q=null,cq=null;while(i++<420){if(S.phase=='skate'){const u=S.t*(2.4+n%5*.9);S.tx=Math.sin(u)*.6;S.ty=n%3?Math.sin(u*.7)*.3:-.1;if(n%4==3){S.tx=-.6+.9*Math.min(1,Math.max(0,(S.t%1.5)-.4)/.4);S.ty=.3-(S.tx+.6)}if(S.pz-gl.z<2+n%4)G.shoot((n%5)/4)}else if(++end>90)break;S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam();const m=[G.gTop,G.gLow].map(o=>new T.Quaternion().setFromRotationMatrix(new T.Matrix4().extractRotation(o.c.matrix))),h=[G.gTop,G.gLow].map(o=>{const x=new T.Vector3().setFromMatrixColumn(o.h.matrix,2),y=new T.Vector3().setFromMatrixColumn(o.h.matrix,1);return[x.normalize(),y.normalize()]});[G.gTop,G.gLow].forEach((o,k)=>{const[s0,e,j,x]=o.arm,f=e.clone().sub(j);W[k].push(f.angleTo(x)*57.3);E[k].push(s0.clone().sub(e).angleTo(f.clone().negate())*57.3);if(q)U[k].push(Math.max(h[k][0].angleTo(q[k][0]),h[k][1].angleTo(q[k][1]))*57.3)});q=h}}const st=a=>{a.sort((x,y)=>x-y);return [.05,.5,.9,.95,.99,1].map(z=>a[Math.min(a.length-1,a.length*z|0)].toFixed(0)).join(' ')};return ['top','low'].map((n,k)=>n+' bend '+st(W[k])+' | elbow '+st(E[k])+' | turn/frame '+st(U[k])).join('\\n')}",v))
  b.close()
