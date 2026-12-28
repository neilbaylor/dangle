# hunt for pops: run rushes in 1/240 s steps and list single-step jumps (a step that differs from the mean of its neighbours) of blade, puck, hands, skates and head, in mm / mrad, with what was going on: scan.py FILE [N rushes]
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 24
s=open(f).read().replace("window.G={S,","window.G={T,cam,gTop,gLow,blade,puck,legs,poseGear,poseCam,S,");n='dbgsc_'+f.replace('/','_');open(n,'w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+n+'#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""([N])=>{const {S,gl,T,blade:B,puck,gTop,gLow,cam,legs}=G,out=[],dt=1/240;S.user=true;let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;G.R.render=()=>{};
   const GES=[t=>[Math.sin(t*5.4)*.6,0],t=>[Math.sin(t*11)*.55,-.05],t=>[Math.sin(t*3.1)*.4+Math.sin(t*7.7)*.25,Math.sin(t*2.3)*.25],(t,h)=>{const u=t%1.4;return u<.33?[-.62*h,.3]:u<.73?[(-.62+.92*(u-.33)/.4)*h,.3-(u-.33)/.4]:[.3*h,-.05]},t=>[.66*Math.sin(t*1.2),0],t=>[Math.sin(t*2)*.3,Math.sin(t*6)*.45-.2]];
   const p=new T.Vector3(),q=new T.Quaternion(),e=new T.Euler(),EV=[],names=['blade x','blade y','blade z','blade turn','puck x','puck y','puck z','top hand','low hand','skateR','skateL','head x','head y','head z','head pitch','head yaw','head roll'];
   const rec=()=>{const v=[],h=S.hand;B.updateMatrixWorld();p.setFromMatrixPosition(B.matrixWorld);v.push(p.x*h-S.bx*h,p.y,p.z-S.bz);B.getWorldQuaternion(q);e.setFromQuaternion(q,'YXZ');v.push(e.y*.3);
    v.push((puck.position.x-S.bx)*h,puck.position.y,puck.position.z-S.bz);p.setFromMatrixPosition(gTop.h.matrix);v.push(p.x+p.y+p.z-S.bz-S.bx*h);p.setFromMatrixPosition(gLow.h.matrix);v.push(p.x+p.y+p.z-S.bz-S.bx*h);
    for(const o of legs)v.push(o.a.position.x-S.bx+o.a.position.y+o.a.position.z-S.bz);v.push(cam.position.x,cam.position.y,cam.position.z,cam.rotation.x,cam.rotation.y,cam.rotation.z);return v};
   for(let n=0;n<N;n++){const hand=n%2?1:-1;S.hand=hand;G.reset();S.hold=true;const g=GES[n%GES.length],gap=[2.2,3,4,5.5,7,9,12][n%7];while(S.pz-gl.z>19){S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam()}
    let A=[],C=[],end=0,t0=S.t;for(let i=0;i<6000;i++){if(S.phase=='skate'){const[x,y]=g(S.t-t0,hand);S.tx=x;S.ty=y;if(S.pz-gl.z<gap)G.shoot(.15+.25*(n%4),n%3==1?.8:n%3==2?-.8:0)}else if(++end>620)break;
     const c0=S.phase+(S.phase=='skate'?':'+S.dm:S.shot?.w>0?':windup':'');S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam();A.push(rec());C.push(c0+'>'+S.phase+(S.phase=='skate'?':'+S.dm:S.shot?.w>0?':windup':'')+' t'+(S.phase=='skate'?'':(S.t-S.tw).toFixed(3))+' skid'+S.skid.toFixed(2)+' v'+S.v.toFixed(1))}
    for(let i=12;i<A.length-1;i++)for(let k=0;k<names.length;k++){const d=A[i][k]-A[i-1][k],m=(A[i-1][k]-A[i-2][k]+A[i+1][k]-A[i][k])/2,j=Math.abs(d-m)*1000;if(j>(k>13?1.2:k>10?1.5:k==3?6:k>6&&k<11?4:5)&&!(k>3&&k<7&&Math.abs(A[i][6])>2.5))EV.push([j,names[k],'rush'+n+' i'+i+' '+C[i]])}}
   const by={};for(const e of EV){const key=e[1]+' | '+e[2].split(' ')[2];(by[key]??=[]).push(e[0])}
   const L=Object.entries(by).map(([k,a])=>[Math.max(...a),a.length,k]).sort((a,b)=>b[0]-a[0]);
   out.push('jumps found: '+EV.length+' in '+N+' rushes');for(const[m,c,k]of L.slice(0,40))out.push(m.toFixed(1).padStart(7)+' x'+String(c).padStart(4)+'  '+k);
   EV.sort((a,b)=>b[0]-a[0]);out.push('-- biggest');for(const e of EV.slice(0,12))out.push(e[0].toFixed(1).padStart(7)+' '+e[1].padEnd(10)+' '+e[2]);
   return out}""",[N]): print(l)
  b.close()
import os;os.remove(n)
