# real thumb releases: where the shot goes: flick.py FILE
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];open('dbgf.html','w').write(open(f).read())
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgf.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,c=document.getElementById('c'),o=[];G.R.render=()=>{};S.user=true;let T=1e4,X,Y;const ev=(t)=>{const e=new PointerEvent(t,{clientX:X,clientY:Y,pointerId:1,bubbles:true});Object.defineProperty(e,'timeStamp',{value:T});c.dispatchEvent(e)},fr=n=>{while(n-->0){T+=16.7;G.frame(1/60)}},go=(dx,dy,n)=>{const x=X,y=Y;for(let i=1;i<=n;i++){X=x+dx*i/n;Y=y+dy*i/n;ev('pointermove');fr(1)}};
   for(const g of [8,6,3.5])for(const [n,pre,dx,dy,k] of [['flick flat right',0,80,0,5],['flick flat left',0,-80,0,5],['flat left, little lift',0,-80,-20,5],['flat right, dips a bit',0,80,15,5],['half and half right',0,65,-50,5],['up and right',0,55,-80,5],['up and left',0,-55,-80,5],['straight up',0,0,-90,5],['puck right, sweep left, let go',85,-170,-8,8],['puck right, slow drift left',85,-20,0,8],['just let go',85,0,0,0]]){G.reset();S.hold=true;X=195;Y=560;ev('pointercancel');ev('pointerdown');while(S.pz-gl.z>g+(8+14+k)*.15)fr(1);if(pre)go(pre,0,8);else go(28,0,4);fr(14);if(k)go(dx,dy,k);T+=8;const px=S.px;ev('pointerup');const s=S.shot;o.push((g+'m ')+n.padEnd(32)+(s&&s.nx!=null?'puck at '+px.toFixed(2)+'  -> crosses at '+s.nx.toFixed(2)+' height '+s.b.y.toFixed(2):'no shot'))}return o.join('\\n')}"""));b.close()
import os;os.remove('dbgf.html')
