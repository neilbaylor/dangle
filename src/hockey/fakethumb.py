# real touches: does a flick that stops make a fake, a flick that lifts a shot, and ordinary stickhandling neither? fakethumb.py FILE
import sys,time
from playwright.sync_api import sync_playwright
f=sys.argv[1]
JS="""async ([pts,lift])=>{const {S,gl}=G,cv=document.getElementById('c');const ev=(t,x,y,ts)=>{const e=new PointerEvent(t,{pointerId:7,clientX:x,clientY:y,bubbles:true,pointerType:'touch'});Object.defineProperty(e,'timeStamp',{value:ts});cv.dispatchEvent(e)};
 S.user=true;G.reset();S.pre=0;for(let i=0;i<900&&S.pz-gl.z>9;i++)G.step(1/60);let now=performance.now(),real=performance.now.bind(performance);let clock=now;performance.now=()=>clock;let fakes=0,x=195,y=520;ev('pointerdown',x,y,clock);
 const fr=()=>{const a=S.fk;G.frame(1/60);if(S.fk>a)fakes++};
 for(const [dx,dy,n] of pts)for(let i=0;i<n;i++){clock+=1000/60;x+=dx;y+=dy;if(dx||dy)ev('pointermove',x,y,clock);fr();if(S.phase!='skate')break}
 if(lift){clock+=8;ev('pointerup',x,y,clock)}
 const ph=S.phase;performance.now=real;ev('pointerup',x,y,clock);return [fakes,ph,S.moves]}"""
C=[('flick up and hold',[(2,0,3),(0,-26,4),(0,0,14)],False,'1 fake'),('flick up and lift',[(2,0,3),(0,-26,4)],True,'shot'),('flick up, lift late',[(2,0,3),(0,-26,4),(0,0,2)],True,'shot'),('medium flick, hold',[(2,0,3),(0,-20,4),(0,0,14)],False,'none'),('long slow push, hold',[(0,-12,9),(0,0,14)],False,'none'),('small flick, hold',[(2,0,3),(0,-14,4),(0,0,14)],False,'none'),('quick jab in a dangle',[(20,0,5),(4,-22,2),(-20,3,8),(0,0,8)],False,'none'),('dangle with a push',[(20,0,5),(-8,-18,4),(20,4,8),(0,0,8)],False,'none'),
 ('side to side',[(22,0,5),(-22,0,8),(22,0,8),(-22,0,5)],False,'none'),('side to side, arcing',[(20,-5,5),(-20,5,8),(20,-6,8),(-20,6,5)],False,'none'),('diagonal sweep',[(18,-14,6),(0,0,14)],False,'none'),('slow push up',[(0,-5,16),(0,0,14)],False,'none'),('pull back (toe drag)',[(-10,0,4),(4,16,9),(0,0,12)],False,'none'),('dangle, big push, back',[(-18,0,6),(3,-28,4),(-16,2,8),(0,0,8)],False,'none'),('big push into slow drag',[(0,-28,4),(8,0,10),(0,0,8)],False,'none'),('fake then drag across',[(0,-28,4),(0,0,9),(20,0,8),(0,0,6)],False,'1 fake')]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);bad=0
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);pg.evaluate("window.requestAnimationFrame=()=>0")
  for n,pts,l,want in C:
    r=pg.evaluate(JS,[pts,l]);got='shot' if r[1]!='skate' and not r[0] else (f'{r[0]} fake' if r[0] else 'none');bad+=got!=want;print('ok  ' if got==want else 'FAIL',n.ljust(24),got,r)
  print('bad',bad);b.close()
