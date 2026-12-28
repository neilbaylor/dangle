# biggest frame-to-frame jumps in speed of the blade and the puck (as seen from the body) while stickhandling, and what the hands were doing: pops.py FILE [fps]
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];fps=int(sys.argv[2]) if len(sys.argv)>2 else 60
s=open(f).read().replace("window.G={S,","window.G={T,cam,gTop,gLow,blade,puck,legs,poseGear,poseCam,S,");n='dbgpp_'+f.replace('/','_');open(n,'w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+n+'#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""([fps])=>{const {S,gl,T,blade:B,puck,cam}=G,out=[],dt=1/fps;S.user=true;let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;G.R.render=()=>{};
   const GES={side:t=>[Math.sin(t*5.4)*.6,0],fast:t=>[Math.sin(t*11)*.55,-.05],snap:t=>[(t*3.75|0)%2?.6:-.6,0],small:t=>[Math.sin(t*7)*.2,0],idle:t=>[.15,0],
     wander:t=>[Math.sin(t*3.1)*.4+Math.sin(t*7.7)*.25,Math.sin(t*2.3)*.25],drag:(t,h)=>{const u=t%1.4;return u<.33?[-.62*h,.3]:u<.73?[(-.62+.92*(u-.33)/.4)*h,.3-(u-.33)/.4]:[.3*h,-.05]},
     pull:t=>[Math.sin(t*2)*.3,Math.sin(t*6)*.45-.2],hold:t=>[t%2<1?.66:-.66,0]};
   const p=new T.Vector3(),all=[];const st={};
   for(const k in GES)for(const hand of[1,-1]){S.hand=hand;G.reset();S.hold=true;while(S.pz-gl.z>20){S.dt=dt;G.step(dt);G.poseGear(dt)}let L=null,L2=null,dm0='',t0=S.t,i=0,A=[],Pk=[];
    while(S.phase=='skate'&&S.pz-gl.z>3){const[x,y]=GES[k](S.t-t0,hand);S.tx=x;S.ty=y;const d0=S.dm;S.dt=dt;G.step(dt);G.poseGear(dt);B.updateMatrixWorld();p.setFromMatrixPosition(B.matrixWorld);
     const v=[p.x*hand-S.bx*hand,p.y,p.z-S.bz,(S.px-S.bx)*hand,S.pz-S.bz];
     if(L2){const d=j=>(v[j]-2*L[j]+L2[j])*1000,ab=Math.hypot(d(0),d(1),d(2)),ap=Math.hypot(d(3),d(4));A.push(ab);Pk.push(ap);all.push([ab,'blade',k,hand,i,d0+'>'+S.dm,S.sd,S.td,d(0),d(1),d(2)]);all.push([ap,'puck ',k,hand,i,d0+'>'+S.dm,S.sd,S.td,d(3),0,d(4)])}
     L2=L;L=v;i++}
    const q=(a,f)=>a.slice().sort((x,y)=>x-y)[a.length*f|0];(st[k]??=[]).push('h'+hand+' blade med '+q(A,.5).toFixed(1)+' p95 '+q(A,.95).toFixed(0)+' max '+q(A,.999).toFixed(0)+' | puck med '+q(Pk,.5).toFixed(1)+' p95 '+q(Pk,.95).toFixed(0)+' max '+q(Pk,.999).toFixed(0))}
   for(const k in st)out.push(k.padEnd(7)+st[k].join('   '));
   for(const w of['blade','puck ']){out.push('-- worst '+w+' (mm per frame^2, x/y/z)');all.filter(a=>a[1]==w).sort((a,b)=>b[0]-a[0]).slice(0,10).forEach(a=>out.push('  '+a[0].toFixed(0).padStart(4)+' '+a[2].padEnd(7)+'h'+a[3]+' f'+a[4]+' '+a[5].padEnd(12)+' sd '+a[6].toFixed(2)+' td '+a[7].toFixed(2)+' ['+a[8].toFixed(0)+'/'+a[9].toFixed(0)+'/'+a[10].toFixed(0)+']'))}
   return out}""",[fps]): print(l)
  b.close()
import os;os.remove(n)
