# biggest jolts of the head (camera) in shot/stop over several rushes: camj.py FILE...   prints max and top-3 mean of acc (mm/frame^2 at 60) and pitch/roll/yaw acc (mrad), by phase window
import sys
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl}=G,out=[],dt=0.0166667;G.R.render=()=>{};S.user=true;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const W={},EV=[];
 const add=(k,v,i)=>{(W[k]??=[]).push(v)};
 for(let n=0;n<24;n++){S.hand=n%2?1:-1;G.reset();S.hold=true;const gap=[2.4,3.4,4.5,6,8,10][n%6],sw=n%4>1?(n%8>5?-.66:.66):0;let L=null,L2=null,end=0,ts=-1;
  for(let i=0;i<700;i++){if(S.phase=='skate'){const g=S.pz-gl.z;S.tx=sw&&g<16?sw:Math.sin(S.t*3)*.4;if(g<gap)G.shoot(.2+.2*(n%4))}else{if(ts<0)ts=i;if(++end>100)break}
   S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam();const c=cam,v=[G.outX?0:0,c.position.x,c.position.y,c.position.z,c.rotation.x,c.rotation.y,c.rotation.z];
   // camera in the table frame moves with the body: take the body's steady glide out by using acceleration only
   if(L2){const d=k=>(v[k]-2*L[k]+L2[k])*1000,a=Math.hypot(d(1),d(2),d(3)),r=Math.hypot(d(4),d(5),d(6));const ph=S.phase=='skate'?'skate':i-ts<12?'release':S.v>0.05?'stop':'rest';add(ph+' move',a);add(ph+' turn',r);EV.push([a,ph+' move n'+n+' f'+(ts<0?i:i-ts)+' gap'+gap+' sw'+sw+' ['+d(1).toFixed(0)+'/'+d(2).toFixed(0)+'/'+d(3).toFixed(0)+'] skid'+S.skid.toFixed(2)+' br'+S.br.toFixed(2)+' v'+S.v.toFixed(1)+' go'+S.go.toFixed(2)+' lat'+S.lat.toFixed(1)]);EV.push([r,ph+' turn n'+n+' f'+(ts<0?i:i-ts)+' gap'+gap+' sw'+sw+' ['+d(4).toFixed(1)+'/'+d(5).toFixed(1)+'/'+d(6).toFixed(1)+'] skid'+S.skid.toFixed(2)+' br'+S.br.toFixed(2)+' foc'+S.foc.toFixed(2)+' lat'+S.lat.toFixed(1)])}
   L2=L;L=v}}
 for(const k of Object.keys(W).sort()){const a=W[k].sort((x,y)=>y-x);out.push(k.padEnd(14)+' max '+a[0].toFixed(1).padStart(5)+'  top10 '+(a.slice(0,10).reduce((x,y)=>x+y)/10).toFixed(1).padStart(5)+'  p99 '+a[a.length/100|0].toFixed(1).padStart(5)+'  median '+a[a.length>>1].toFixed(2))}
if(location.hash.includes('ev'))for(const k of Object.keys(W).sort()){EV.filter(e=>e[1].startsWith(k)).sort((x,y)=>y[0]-x[0]).slice(0,5).forEach(e=>out.push('   '+e[0].toFixed(1)+' '+e[1]))}
 return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in [a for a in sys.argv[1:] if a!='ev']:
    s=open(f).read().replace('window.G={S,','window.cam=cam;window.G={poseGear,poseCam,S,');open('dbgcj.html','w').write(s)
    pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgcj.html#still'+('ev' if 'ev' in sys.argv else ''),wait_until='domcontentloaded');print('=====',f);print(pg.evaluate(J));pg.close()
  b.close()
import os;os.remove('dbgcj.html')
