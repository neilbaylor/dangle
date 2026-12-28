# the stop frame by frame: position/turn change of skates and camera, worst moments and which variable: stopj.py FILE
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
s=open(f).read().replace("window.G={S,","window.G={cam,T,legs,poseGear,poseCam,S,")
open('dbgk.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgk.html#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""()=>{const {S,gl,T}=G,dt=1/60;S.user=true;let sd=9;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const out=[];
   for(let n=0;n<10;n++){S.hand=n%2?1:-1;G.reset();S.hold=true;let i=0,end=0,A=[];while(i++<620){if(S.phase=='skate'){const u=S.t*(2.4+n%5*.9);S.tx=Math.sin(u)*.6;S.ty=0;if(S.pz-gl.z<[2.6,3.4,4.5,6,8][n%5])G.shoot((n%5)/4)}else if(++end>130)break;S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam();if(S.phase!='skate'||S.skid>.001){const r=[S.t,S.v,S.skid,S.br,S.hard];for(const o of G.legs)r.push(o.a.position.x,o.a.position.y,o.a.position.z,o.a.quaternion.clone());A.push(r)}}
    let w=[];for(let i=2;i<A.length;i++)for(const k of [5,9]){const a=[0,1,2].map(j=>A[i][k+j]-2*A[i-1][k+j]+A[i-2][k+j]);w.push([Math.hypot(...a)*1000,i,k,a.map(x=>(x*1000).toFixed(0)).join('/')])}
    w.sort((p,q)=>q[0]-p[0]);out.push('run'+n+' stopFrames '+A.length+' hard '+S.hard.toFixed(2)+' | '+w.slice(0,4).map(([m,i,k,a])=>m.toFixed(0)+'mm['+a+'] t='+A[i][0].toFixed(2)+' v='+A[i][1].toFixed(2)+' skid='+A[i][2].toFixed(2)+' br='+A[i][3].toFixed(2)).join('  '))}return out}"""): print(l)
  b.close()
import os;os.remove('dbgk.html')
