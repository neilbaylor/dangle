# does the blade ever cut through the puck? also: is the stick rigid (angle blade/shaft), shot timing, toe drags by accident and on purpose
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1] if len(sys.argv)>1 else 'index.html'
s=open(f).read().replace("window.G={S,","window.G={T,cam,gTop,gLow,blade,puck,poseGear,poseCam,S,");n='dbgp_'+f;open(n,'w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+n+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl,T,blade:B,puck,gTop,gLow}=G,out=[];S.user=true;S.hand=1;let sd=11;const seed=k=>{sd=k;Math.random=()=>(sd=sd*16807%2147483647)/2147483647};
   const cv=u=>.066*Math.pow(Math.min(1,Math.max(0,(u-.22)/.78)),1.75),m=new T.Matrix4(),P=new T.Vector3(),q=new T.Vector3(),a=new T.Vector3(),c=new T.Vector3();
   const lie=()=>{B.updateMatrix();a.setFromMatrixPosition(gTop.h.matrix);c.setFromMatrixPosition(gLow.h.matrix).sub(a).normalize();q.set(0,0,-1).transformDirection(B.matrix);return Math.acos(Math.min(1,c.dot(q)))*57.3};
   const probe=()=>{B.updateMatrix();m.copy(B.matrix).invert();P.set(puck.position.x*S.hand,puck.position.y,puck.position.z).applyMatrix4(m);const u=-P.z/.36,lat=P.x-cv(u);q.set(0,.003,P.z).applyMatrix4(B.matrix);return{u,lat,low:q.y,deep:u>-.05&&u<1.02?Math.max(0,.0545-Math.abs(lat)):0}};
   const G0=(d)=>{G.reset();S.hold=true;while(S.pz-gl.z>d){G.step(1/60);G.poseGear(1/60)}},dt=1/120;
   const run=(nm,fn,d,N,shot)=>{let fr=0,cut=0,worst=0,thru=0,sw=0,h=[],L=[],us=[],pr=null;for(const hand of[1,-1])for(let r=0;r<3;r++){seed(11+r*7);S.hand=hand;G0(d);pr=null;for(let i=0;i<N;i++){const t=i*dt;const v=fn(t+r*.05);S.tx=v[0]*hand;if(v[1]!==S.lty)S.ty=S.lty=v[1];if(shot&&i==shot)G.shoot(.5);G.step(dt);G.poseGear(dt);G.poseCam();if(S.phase!='skate'&&(S.phase!='shot'||S.t-S.tw>.03))break;if(shot&&i<shot)continue;const o=probe();fr++;L.push(lie());if(!S.free||shot)us.push(o.u);
      if(o.low<.03&&o.deep>.004){cut++;worst=Math.max(worst,o.deep)}if(pr&&Math.sign(pr.lat)!=Math.sign(o.lat)&&o.u>0&&o.u<1){sw++;h.push(Math.min(o.low,pr.low));if(Math.min(o.low,pr.low)<.03)thru++}pr=o}}
      L.sort((a,b)=>a-b);us.sort((a,b)=>a-b);h.sort((a,b)=>a-b);out.push(nm.padEnd(12)+' frames '+fr+'  cutting '+(100*cut/fr).toFixed(1)+'% worst '+(worst*100).toFixed(1)+' cm  side changes '+sw+' through '+thru+' median height '+((h[h.length>>1]||0)*100).toFixed(1)+' cm  lie '+L[L.length*.02|0].toFixed(0)+'-'+L[L.length*.98|0].toFixed(0)+'  contact at u '+us[us.length*.1|0].toFixed(2)+'/'+us[us.length>>1].toFixed(2)+'/'+us[us.length*.9|0].toFixed(2))};
   run('side',t=>[Math.sin(t*5.4)*.6,0],11,170);run('fast side',t=>[Math.sin(t*9)*.55,.05*Math.sin(t*5)],11,170);run('snap',t=>[(t/.27|0)%2?.6:-.6,0],11,170);run('small',t=>[Math.sin(t*7)*.22,0],11,170);run('idle',t=>[-.1,0],11,170);
   run('toe drag',t=>t<.33?[-.62,.3]:t<.73?[-.62+2.3*(t-.33),.3-2.1*(t-.33)]:[.3,-.05],11,150);
   run('forehand',t=>[-.35,.05],8,80,52);run('backhand',t=>[.6,.05],8,80,52);run('shot moving',t=>[Math.sin(t*9)*.55,0],9,100,64);run('drag shot',t=>t<.33?[-.62,.3]:[-.62+Math.min(.92,2.3*(t-.33)),Math.max(-.6,.3-2.1*(t-.33))],11,130,96);
   // puck against blade through the wind-up, frame by frame at 60
   for(const [nm,x] of[['fore',-.35],['back',.6]]){seed(5);S.hand=1;G0(8);S.ty=.05;S.tx=x;for(let i=0;i<26;i++){G.step(1/60);G.poseGear(1/60);G.poseCam()}G.shoot(.5);const o=[];for(let i=0;i<13;i++){G.step(1/60);G.poseGear(1/60);G.poseCam();const r=probe();o.push((r.lat*100).toFixed(0)+'@'+r.u.toFixed(1)+(S.shot.w>0?'':'*'))}out.push(nm+' shot, puck to blade cm @ place on blade (* released): '+o.join(' '))}
   // toe drags: by accident (thumb arcs, sloppy side to side) and on purpose
   const trig=(fn,N,hz=60)=>{let k=0;for(const hand of[1,-1])for(let r=0;r<6;r++){seed(3+r);S.hand=hand;G0(14);const a=[...Array(4)].map(()=>Math.random());let on=0;for(let i=0;i<N*hz/60;i++){const t=i/hz,v=fn(t,a);S.tx=v[0]*hand;if(S.py0===undefined||1){S.ty=Math.max(-.7,Math.min(.42,S.ty+(v[1]-(S.pv1??v[1]))));S.pv1=v[1]}G.step(1/hz);if(S.dm=='drag'&&!on){k++;on=1}if(S.dm!='drag')on=0}S.pv1=undefined}return k};
   const s=Math.sin,co=Math.cos,ramp=(t,a,b,T)=>a+(b-a)*Math.min(1,Math.max(0,t/T));
   out.push('accidental in 12 runs of 1.5 s: arc '+trig((t,a)=>[.6*s(t*(4.5+3*a[0])),-.16*s(t*(4.5+3*a[0]))**2],90)+', arc other way '+trig((t,a)=>[.6*s(t*(4.5+3*a[0])),.16*s(t*(4.5+3*a[0]))**2],90)+', slanted '+trig((t,a)=>[.6*s(t*(5+3*a[0])),.22*s(t*(5+3*a[0]))],90)+', slanted other way '+trig((t,a)=>[.6*s(t*(5+3*a[0])),-.22*s(t*(5+3*a[0]))],90)+', drifting down '+trig((t,a)=>[.5*s(t*6),-.25*t],90)+', wobble '+trig((t,a)=>[.6*s(t*6),.1*s(t*13+a[0]*6)],90));
   for(const hz of[30,60,120])out.push(hz+' fps, on purpose of 12: diagonal '+trig(t=>[ramp(t-.35,-.6,.3,.4),.3+ramp(t-.35,0,-.9,.4)],54,hz)+', straight down '+trig(t=>[-.5,.2+ramp(t-.35,0,-.6,.3)],54,hz)+', slow '+trig(t=>[ramp(t-.35,-.6,.2,.8),.2+ramp(t-.35,0,-.8,.8)],80,hz)+', flat pull '+trig(t=>[ramp(t-.35,-.6,.3,.35),.1+ramp(t-.35,0,-.45,.35)],54,hz)+', quick '+trig(t=>[ramp(t-.35,-.6,.1,.15),.2+ramp(t-.35,0,-.6,.15)],50,hz));
   return out.join('\\n')}"""))
  b.close()
