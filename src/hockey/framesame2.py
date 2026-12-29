# The 3D picture itself, read straight off the canvas at ~70 moments through a whole visit (home, tap to start, pickup, rush with stickhandling, shot, save, wait, the whip into the
# next rush, a goal, home again), in two builds at the same seeds: framesame.py OLD.html NEW.html [EVERY=9] [HAND=1] [WxH=390x760]    Same folder for both (or full paths).
import sys,os,base64
import numpy as np
from playwright.sync_api import sync_playwright
fs=[os.path.abspath(x) for x in sys.argv[1:3]];EV=int((sys.argv+['']*9)[3] or 9);HAND=int((sys.argv+['']*9)[4] or 1);W,H=map(int,((sys.argv+['']*9)[5] or '390x760').split('x'))
J="""([EV,HAND])=>{const {S,gl}=G,R=G.R,g=R.getContext(),r0=R.render;let sd=77;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.t=0;gl.mem.length=0;if(gl.spots)gl.spots.length=0;gl.lean=gl.high=0;G.hand(HAND);S.goals=S.shots=0;
 window.STEPS=(function*(){let c=0;const f=function*(tag){const show=c++%EV==0;R.render=show?r0:()=>{};G.frame(1/60);R.render=r0;if(show){const w=g.drawingBufferWidth,h=g.drawingBufferHeight,b=new Uint8Array(w*h*4);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,b);yield [tag,w,h,b]}};
  S.user=false;G.reset();G.R.render=()=>{};G.frame(1/60);G.R.render=r0;for(let i=0;i<EV*12;i++)yield* f('home');let n=0;const st=()=>S.tx=HAND*.5*Math.sin(n++*.13);
  G.takeOver();S.hold=true;for(let k=0;k<200&&S.pre>0;k++){st();yield* f('pickup')}for(let k=0;k<400&&S.pz-gl.z>5&&S.phase=='skate';k++){st();yield* f('rush')}G.shoot(.5,0);for(let k=0;k<400&&!S.wait;k++)yield* f(S.phase);for(let i=0;i<EV*4;i++)yield* f('wait');
  G.takeOver();S.hold=true;for(let k=0;k<200&&S.pre>0;k++)yield* f('whip');for(let k=0;k<400&&S.pz-gl.z>5&&S.phase=='skate';k++){S.tx=HAND*.2;yield* f('rush 2')}G.shoot(.8,.84*HAND);for(let k=0;k<400&&!S.wait;k++){if(k<30)gl.x=-.88*HAND;yield* f(S.phase+' 2')}document.getElementById('home').onclick();for(let i=0;i<EV*8;i++)yield* f('back home')})()}"""
NX="()=>{const v=STEPS.next();if(v.done)return null;const [t,w,h,b]=v.value;let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode.apply(null,b.subarray(i,i+32768));return [t,w,h,btoa(s)]}"
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);P=[]
  for f in fs:
    d,h=os.path.split(f);dn=f'{d}/dbgfs{os.getpid()}.html';open(dn,'w').write(open(f).read().replace('window.G={S,','window.G={hand:setHand,takeOver,S,'))
    pg=b.new_page(viewport={'width':W,'height':H});pg.add_init_script('{let s=77;Math.random=()=>(s=s*16807%2147483647)/2147483647}');pg.set_default_timeout(250000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');os.remove(dn);pg.evaluate(J,[EV,HAND]);P.append(pg)
  n=bad=0;W_={}
  while 1:
    A,B=[q.evaluate(NX) for q in P]
    if not A or not B:
      if bool(A)!=bool(B):print('one ran longer')
      break
    x,y=[np.frombuffer(base64.b64decode(z[3]),'uint8').astype(int) for z in(A,B)];d=abs(x-y);n+=1;
    if d.mean()>1: from PIL import Image;[Image.fromarray(z.reshape(A[2],A[1],4)[::-1,:,:3].astype('uint8')).save(f'/tmp/m2/dd_{n}_{i}.png') for i,z in enumerate((x,y))];print('BIG',n,A[0],round(d.mean(),1))
    w=W_.setdefault(A[0],[0,0,0,0]);w[0]+=1;w[1]+=d.max()>0;w[2]=max(w[2],int(d.max()));w[3]=max(w[3],float((d.reshape(-1,4).max(1)>0).mean()*100));bad+=d.max()>0 or A[0]!=B[0]
  print(n,'moments,',bad,'differ');[print('  ',k.ljust(10),f'{v[0]} moments, {v[1]} differ, most {v[2]} of 255, on {v[3]:.3f}% of the picture') for k,v in W_.items()];b.close()
