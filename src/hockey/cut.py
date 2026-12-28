# real thumb drags: how far out the finger goes -> how hard the cut; and quick dekes must not steer: cut.py FILE
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];open('dbgc.html','w').write(open(f).read().replace("window.G={S,","window.G={arc,S,"))
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgc.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,c=document.getElementById('c'),o=[];G.R.render=()=>{};S.user=true;let T=1e4;
   const ev=(t,x)=>{const e=new PointerEvent(t,{clientX:x,clientY:560,pointerId:1,bubbles:true});Object.defineProperty(e,'timeStamp',{value:T});c.dispatchEvent(e)},fr=n=>{while(n-->0){T+=16.7;G.frame(1/60)}},go=(x0,x1,n)=>{for(let i=1;i<=n;i++){ev('pointermove',x0+(x1-x0)*i/n);fr(1)}};
   const start=()=>{G.reset();S.hold=true;ev('pointercancel',195);ev('pointerdown',195);while(S.pz-gl.z>17)fr(1)},end=()=>ev('pointercancel',0);
   for(const px of [30,50,65,80,95,110,130,150,170]){start();go(195,195+px,8);fr(45);o.push('finger '+px+'px out: puck '+S.tx.toFixed(2)+' past '+S.ov.toFixed(2)+' sideways '+S.lat.toFixed(1)+' m/s, angle '+(Math.asin(S.lat/9)*57.3).toFixed(0)+' deg');end()}
   for(const [px,n,rest] of [[60,8,0],[85,8,0],[85,8,6],[110,9,0],[110,9,6]]){start();let m=0,x=195;for(let k=0;k<5&&S.phase=='skate';k++){const to=195+(k%2?-px:px);for(let i=1;i<=n;i++){ev('pointermove',x+(to-x)*i/n);fr(1);m=Math.max(m,Math.abs(S.lat))}x=to;for(let i=0;i<rest;i++){fr(1);m=Math.max(m,Math.abs(S.lat))}}o.push('deke +-'+px+'px, '+n+' frames across, '+rest+' resting: most sideways '+m.toFixed(1)+' end angle '+(G.arc.a*57.3).toFixed(1));end()}
   return o.join('\\n')}"""));b.close()
import os;os.remove('dbgc.html')
