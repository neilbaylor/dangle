import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1] if len(sys.argv)>1 else 'index.html'
s=open(f).read().replace("window.G={S,","window.G={cam,T,gTop,gLow,legs,blade,torso,head,pads,mitt,block,arms,G,poseGear,poseCam,poseGoalie,pocket,puck,S,")
open('dbgj.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgj.html#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""()=>{const {S,gl,T}=G,dt=1/60;S.user=true;let sd=9;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;
   const parts={camera:G.cam,topHand:G.gTop.h,topCuff:G.gTop.c,lowHand:G.gLow.h,lowCuff:G.gLow.c,blade:G.blade,skateR:G.legs[0].a,skateL:G.legs[1].a,shinR:G.legs[0].b,goalieBody:G.torso,goalieHead:G.head,padL:G.pads[0],padR:G.pads[1],mitt:G.mitt,blocker:G.block,goalie:G.G};
   const P={},R={},LG=[];for(const k in parts)P[k]=[];
   const snap=()=>{for(const k in parts){const o=parts[k];o.updateWorldMatrix(true,false);const p=new T.Vector3(),q=new T.Quaternion(),s=new T.Vector3();if(o!==G.cam&&!/goalie|pad|mitt|block/i.test(k)){const m=new T.Matrix4().copy(o.matrixWorld);if(S.hand<0)m.premultiply(new T.Matrix4().makeScale(-1,1,1));m.decompose(p,q,s);p.x-=S.bx*0;p.z-=S.bz}else{o.matrixWorld.decompose(p,q,s);if(k=='camera')p.z-=S.bz}P[k].push([p,q,S.phase,S.t,S.run])}};
   for(let n=0;n<14;n++){S.hand=n%2?1:-1;G.reset();S.hold=true;let i=0,end=0;while(i++<520){if(S.phase=='skate'){const u=S.t*(2.4+n%5*.9);S.tx=Math.sin(u)*.6;S.ty=n%3?Math.sin(u*.7)*.3:-.1;if(S.pz-gl.z<2+n%4)G.shoot((n%5)/4)}else if(++end>110)break;S.dt=dt;G.step(dt);G.poseGear(dt);G.poseCam();G.poseGoalie(S.t);G.pocket();snap();LG.push([S.phase,S.t.toFixed(2),S.shot?.w?.toFixed(3),(S.shot?.t||0).toFixed(3),'fx',S.fx.toFixed(3),'fy',S.fy.toFixed(3),'yw',S.yw.toFixed(2),'side',S.vs.toFixed(2),'td',S.td.toFixed(2),'foc',S.foc.toFixed(2),'pz-bz',(S.pz-S.bz).toFixed(2),'hand',S.hand,'tH',G.gTop.h.matrix.elements.slice(12,15).map((v,i)=>(v-(i==2?S.bz:i==0?S.bx*S.hand:0)).toFixed(2)).join()].join(' '))}}
   const out=[];for(const k in P){const a=P[k],acc=[],rot=[];let last=0;for(let i=2;i<a.length;i++){if(a[i][4]!=a[i-2][4])continue;const v1=a[i][0].clone().sub(a[i-1][0]),v0=a[i-1][0].clone().sub(a[i-2][0]);acc.push([v1.sub(v0).length()*1000,i]);const w1=a[i][1].angleTo(a[i-1][1]),w0=a[i-1][1].angleTo(a[i-2][1]);rot.push([Math.abs(w1-w0)*57.3,i])}
    const st=(x)=>{x.sort((p,q)=>q[0]-p[0]);const m=x[x.length>>1][0];return 'med '+m.toFixed(1)+' p99 '+x[x.length/100|0][0].toFixed(1)+' max '+x.slice(0,3).map(z=>z[0].toFixed(0)+'@'+a[z[1]][2]+(a[z[1]][3]-0).toFixed(2)).join(', ')};out.push(k.padEnd(11)+' move(mm): '+st(acc)+'   turn(deg): '+st(rot))}return LG.filter(l=>{const t=+l.split(' ')[1];return t>56.65&&t<56.86||t>38.74&&t<38.9})}"""): print(l)
  b.close()
