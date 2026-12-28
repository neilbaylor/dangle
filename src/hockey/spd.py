# thumb height -> speed; arcs and dekes; toe drags against easing off: spd.py FILE
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];open('dbgs.html','w').write(open(f).read().replace("window.G={S,","window.G={arc,S,"))
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgs.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,c=document.getElementById('c'),o=[];G.R.render=()=>{};S.user=true;let T=1e4,X=195,Y=560;
   const ev=(t,x,y)=>{const e=new PointerEvent(t,{clientX:x,clientY:y,pointerId:1,bubbles:true});Object.defineProperty(e,'timeStamp',{value:T});c.dispatchEvent(e)};let mn,mx,dr;const fr=n=>{while(n-->0&&S.phase=='skate'){T+=16.7;G.frame(1/60);mn=Math.min(mn,S.v);mx=Math.max(mx,S.v);dr=dr||S.dm=='drag'}};
   const go=(x1,y1,n)=>{const x0=X,y0=Y;for(let i=1;i<=n;i++){X=x0+(x1-x0)*i/n;Y=y0+(y1-y0)*i/n;ev('pointermove',X,Y);fr(1)}};
   const start=(h=1,g=17)=>{S.hand=h;G.reset();S.hold=true;X=195;Y=560;ev('pointercancel',X,Y);ev('pointerdown',X,Y);while(S.pz-gl.z>g)fr(1);mn=99;mx=0;dr=false};
   for(const dy of [-150,-110,-80,-50,-25,0,25,50,80,110]){start();go(195,560+dy,12);const a=S.v;fr(20);const m=S.v;fr(25);o.push('finger '+(dy<0?-dy+'px up  ':dy+'px down')+' speed after 1/3s '+m.toFixed(1)+', settles '+S.v.toFixed(1)+(dr?'  TOE DRAG!':''))}
   for(const [w,arc] of [[90,20],[90,35],[110,45]]){start();for(let k=0;k<6;k++){const s=k%2?-1:1;for(let i=1;i<=8;i++){const u=-s+2*s*i/8;X=195+(k?u:Math.max(0,s*u)*s)*w;Y=560+arc*u*u;ev('pointermove',X,Y);fr(1)}}o.push('arcing dekes +-'+w+'px dipping '+arc+'px: speed '+mn.toFixed(1)+' to '+mx.toFixed(1)+(dr?'  toe drag':''))}
   for(const h of [1,-1]){for(const [n,fn] of [['wide then down and in, quick',()=>{go(195-85*h,555,8);fr(5);go(195+15*h,680,14)}],['wide then down and in, slow',()=>{go(195-85*h,555,8);fr(5);go(195+15*h,680,30)}],['wide then mostly down',()=>{go(195-85*h,555,8);fr(5);go(195-45*h,670,12)}],['straight down from the middle, quick',()=>{go(195,660,6);fr(10)}],['straight down from the middle, slow',()=>{go(195,660,25)}],['held wide, straight down',()=>{go(195-95*h,560,8);fr(12);go(195-95*h,660,14)}],['deke then straight down',()=>{go(195-85*h,560,8);go(195+20*h,560,8);fr(6);go(195+20*h,660,10)}]]){start(h);fn();const v=S.v;fr(12);o.push((h>0?'L ':'R ')+n.padEnd(38)+(dr?'toe drag':'no drag ')+'  speed '+S.v.toFixed(1)+' pace '+S.pace.toFixed(2))}}
   return o.join('\\n')}"""));b.close()
import os;os.remove('dbgs.html')
