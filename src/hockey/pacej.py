# jolts in the view and body through swinging rushes: biggest change of speed between frames, and where: swingj.py FILE
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
open('dbgj.html','w').write(open(f).read().replace("window.G={S,","window.G={arc,outX,outZ,camera:cam,legs,poseGear,poseCam,S,"))
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgj.html#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""()=>{const {S,gl}=G,c=G.camera,dt=1/60,out=[];let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;
   for(let n=0;n<8;n++){S.hand=n%2?1:-1;const q=n&2?1:-1;G.reset();S.hold=true;let A=[],end=0,cut=[99,7,9,5][n>>1];
    for(let i=0;i<420;i++){const g=S.pz-gl.z;if(S.phase=='skate'){S.tx+=((g>16?.1:g>cut?.66*q:-.66*q)-S.tx)*.35;if(g<[4.5,3.2,2.2,6][n>>1])G.shoot(.6)}else if(++end>70)break;if(S.phase=='skate')S.pace=[g>8?-1:1,g>8?1:-1,-1,1][n>>1];S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam();
     const l=G.legs[0].a.position;A.push([c.position.x,c.position.y,c.position.z,c.rotation.x,c.rotation.y,c.rotation.z,G.outX(l.x,l.z),G.outZ(l.x,l.z),S.phase,g,S.lat,S.v])}
    const w=(ks,m)=>{let b=[0];for(let i=3;i<A.length;i++){const d=Math.hypot(...ks.map(k=>A[i][k]-2*A[i-1][k]+A[i-2][k]))*m;if(d>b[0])b=[d,i]}const a=A[b[1]];return b[0].toFixed(1)+' @'+a[8]+' g'+a[9].toFixed(1)+' lat'+a[10].toFixed(1)};
    out.push('rush'+n+' arc '+(G.arc.a*57.3).toFixed(0)+' v '+Math.max(...A.map(a=>a[11])).toFixed(1)+'..'+A.filter(a=>a[8]=='skate').slice(-1)[0][11].toFixed(1)+' stops '+(S.bz).toFixed(1)+'m out, v '+S.v.toFixed(1)+' | cam mm '+w([0,1,2],1000)+' | turn mrad '+w([3,4,5],1000)+' | foot mm '+w([6,7],1000))}return out}"""): print(l)
  b.close()
import os;os.remove('dbgj.html')
