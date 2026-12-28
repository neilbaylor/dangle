# real thumbs: the finger is read in whole pixels, about 60 times a second, not in step with the frames (some frames get no reading, some two).
# Same gesture fed as a perfect curve and as a real phone would deliver it: shake of blade, puck and view (rms change of speed, m/s^2), touches per second: thumb.py FILE...
import sys
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl}=G,out=[];G.R.render=()=>{};
const GES={still:t=>[.2,0],slow:t=>[Math.sin(t*1.8)*.4,0],easy:t=>[Math.sin(t*4.5)*.5,0],quick:t=>[Math.sin(t*9.6)*.55,0],wide:t=>[.66*Math.min(1,t*3),0],drift:t=>[Math.sin(t*.9)*.3,Math.sin(t*1.3)*.2]};
// feeds: [frames per second, readings per second (0 = one exact value every frame), pixels]
const FEED={'60 ideal':[60,0,0],'60 px':[60,0,1],'60 real':[60,59.3,1],'120 ideal':[120,0,0],'120 real60':[120,60.4,1],'120 real120':[120,119,1],'30 ideal':[30,0,0],'30 real':[30,59.3,1],'90 real':[90,60.4,1]};
for(const g in GES){out.push('== '+g);for(const f in FEED){const[fps,hz,px]=FEED[f],dt=1/fps;let sd=7;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.hold=true;while(S.pz-gl.z>21)G.step(dt);
 const W=390,q=v=>px?Math.round(v*W/2.7)*2.7/W:v;let t=0,tr=0,lx=q(GES[g](0)[0]),ly=0,taps=0,dm=S.dm,A=[[],[],[]],tch=false;S.tx=lx;
 for(let n=0;S.phase=='skate'&&S.pz-gl.z>5&&n<fps*2.2;n++){t+=dt;if(!hz){const[x,y]=GES[g](t);S.tx=q(x);S.ty=y}else while(tr+1/hz<=t){tr+=1/hz;const[x,y]=GES[g](tr),X=q(x);S.tx=Math.max(-.66,Math.min(.66,S.tx+X-lx));lx=X;S.ty=y}
  S.dt=dt;G.frame(dt);if(S.dm=='push'&&dm!='push')taps++;dm=S.dm;A[0].push(S.fx);A[1].push(S.px-S.bx);A[2].push(cam.position.x)}
 const r=a=>{let s=0;for(let i=2;i<a.length;i++){const d=(a[i]-2*a[i-1]+a[i-2])/dt/dt;s+=d*d}return Math.sqrt(s/(a.length-2))};
 out.push('  '+f.padEnd(12)+' blade '+r(A[0]).toFixed(1).padStart(6)+'  puck '+r(A[1]).toFixed(1).padStart(6)+'  view '+r(A[2]).toFixed(2).padStart(5)+'  touches/s '+(taps/(A[0].length*dt)).toFixed(1))}}
return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.cam=cam;window.G={S,');open('dbgth.html','w').write(s)
    pg=b.new_page(viewport={'width':200,'height':390});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgth.html#still',wait_until='domcontentloaded');print('=====',f);print(pg.evaluate(J));pg.close()
  b.close()
import os;os.remove('dbgth.html')
