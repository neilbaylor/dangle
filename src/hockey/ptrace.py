# frame-by-frame trace of blade, puck, hands and head for one scenario: ptrace.py FILE SCEN [fps] [hand]   (SCEN: shot:GAP:TX | drag | snap | stop:GAP | js expression n=>[tx,ty,shootNow])
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];sc=sys.argv[2];fps=int(sys.argv[3]) if len(sys.argv)>3 else 60;hand=int(sys.argv[4]) if len(sys.argv)>4 else 1
s=open(f).read().replace("window.G={S,","window.G={T,cam,gTop,gLow,blade,puck,legs,poseGear,poseCam,S,");n='dbgpt_'+f.replace('/','_');open(n,'w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+n+'#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""([sc,fps,hand])=>{const {S,gl,T,blade:B,puck,gTop,gLow,cam}=G,out=[],dt=1/fps;S.user=true;S.hand=hand;let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;
   G.R.render=()=>{};G.reset();S.hold=true;const a=sc.split(':');let fn,pre=9.5,N=90;
   if(a[0]=='shot'){const g=+a[1],tx=+a[2];pre=g+1.2;fn=n=>[tx,0,S.pz-gl.z<g];N=400}
   else if(a[0]=='drag'){fn=n=>n<20?[-.62*hand,.3,0]:n<44?[(-.62+.92*(n-20)/24)*hand,.3-1*(n-20)/24,0]:[.3*hand,-.05,n>58];N=400}
   else if(a[0]=='snap'){fn=n=>[(n/16|0)%2?.6:-.6,0,0];N=70}
   else if(a[0]=='stop'){const g=+a[1];pre=g+1;fn=n=>[.2,0,S.pz-gl.z<g];N=400}
   else fn=(0,eval)(sc);
   if(location.hash.includes("x"))0;while(S.pz-gl.z>pre){S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam()}
   const p=new T.Vector3(),g=new T.Vector3(),c=new T.Vector3();let L=null,L2=null,shotAt=-1,after=0;
   for(let i=0;i<N;i++){const[x,y,sh]=fn(Math.round(i*60/fps));if(S.phase=='skate'){S.tx=x;S.ty=y;if(sh)G.shoot(.6)}else if(++after>(a[0]=='stop'?150:45)*fps/60)break;
    S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam();B.updateMatrixWorld();p.setFromMatrixPosition(B.matrixWorld);g.setFromMatrixPosition(gTop.h.matrix);
    const v=[p.x*hand-S.bx*hand,p.y,p.z-S.bz,(S.px-S.bx)*hand,S.py,S.pz-S.bz,cam.position.x,cam.position.y,cam.position.z-S.bz,cam.rotation.x,cam.rotation.z,S.bx,S.yw];
    let acc='';if(L2){const d=k=>(v[k]-2*L[k]+L2[k])*1000;acc=' | acc mm blade '+Math.hypot(d(0),d(1),d(2)).toFixed(0).padStart(4)+' puck '+(Math.abs(v[5])<3?Math.hypot(d(3),d(4),d(5)).toFixed(0):'-').padStart(4)+' cam '+Math.hypot(d(6),d(7),d(8)).toFixed(1).padStart(5)+' pitch mrad '+d(9).toFixed(1).padStart(6)+' roll '+d(10).toFixed(1).padStart(6)}
    L2=L;L=v;
    out.push(String(i).padStart(3)+' '+S.phase.padEnd(5)+' '+(S.phase=='skate'?S.dm:'').padEnd(5)+' heel '+v[0].toFixed(3)+','+v[1].toFixed(3)+','+v[2].toFixed(3)+' puck '+v[3].toFixed(3)+','+v[4].toFixed(3)+','+v[5].toFixed(3)+' sd '+S.sd.toFixed(2)+' yw '+S.yw.toFixed(2)+' al '+S.al.toFixed(2)+' v '+S.v.toFixed(2)+' skid '+S.skid.toFixed(2)+' br '+S.br.toFixed(2)+' ln '+S.ln.toFixed(2)+' cam '+v[6].toFixed(3)+','+v[7].toFixed(3)+','+v[8].toFixed(3)+' pit '+v[9].toFixed(3)+acc)}
   return out}""",[sc,fps,hand]): print(l)
  b.close()
import os;os.remove(n)
