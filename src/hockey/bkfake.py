# a fake with the puck on the backhand side takes a bigger flick than on the forehand: bkfake.py FILE
import sys,os
from playwright.sync_api import sync_playwright
f=sys.argv[1]
JS=r"""()=>{const {S,gl}=G,cv=document.getElementById('c'),out=[];G.R.render=()=>0;let clock=performance.now();performance.now=()=>clock;
 const ev=(t,x,y,ts)=>{const e=new PointerEvent(t,{pointerId:7,clientX:x,clientY:y,bubbles:true,pointerType:'touch'});Object.defineProperty(e,'timeStamp',{value:ts});cv.dispatchEvent(e)};
 const go=(side,px,speed)=>{S.user=true;S.hand=1;G.reset();S.pre=0;S.hold=true;S.tx=side*0.5;for(let i=0;i<900&&S.pz-gl.z>11;i++)G.step(1/60);
  let x=195,y=600,t=clock;ev('pointerdown',x,y,t);const n=Math.max(2,Math.round(px/speed/16.7));for(let i=0;i<n;i++){t+=16.7;clock=t;y-=px/n;ev('pointermove',x,y,t);G.frame(1/60)}
  let fk=0;for(let i=0;i<20;i++){t+=16.7;clock=t;G.frame(1/60);if(S.fk>0)fk=1}ev('pointerup',x,y,t);return fk};
 for(const [px,sp] of [[105,2],[120,2.2],[140,2.5],[160,3],[190,3]])out.push(px+'px at '+sp+' px/ms: forehand side '+(go(-1,px,sp)?'fake':'nothing')+', backhand side '+(go(1,px,sp)?'fake':'nothing'));return out.join('\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+os.path.abspath(f)+'#still',wait_until='domcontentloaded');pg.wait_for_function("window.G&&G.S");print(pg.evaluate(JS));b.close()
