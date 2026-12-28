# numbers, no pictures: a flick-and-hold from real touches, frame by frame (puck fore-aft, blade, reach, view, leg, goalie): faketrace.py FILE [lift frame]
import sys,os
from playwright.sync_api import sync_playwright
f=sys.argv[1];LIFT=int(sys.argv[2]) if len(sys.argv)>2 else -1;D=os.path.dirname(os.path.abspath(__file__))
JS="""(LIFT)=>{const {S,gl}=G,cv=document.getElementById('c'),out=[];G.R.render=()=>0;let s=11;Math.random=()=>(s=s*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.hold=true;
 while(S.pz-gl.z>7.5){S.tx=-.12;gl.cool=9;G.frame(1/60)}gl.cool=0;let clk=performance.now();performance.now=()=>clk;
 const ev=(t,x,y)=>{const e=new PointerEvent(t,{pointerId:7,clientX:x,clientY:y,bubbles:true,pointerType:'touch'});Object.defineProperty(e,'timeStamp',{value:clk});cv.dispatchEvent(e)};let y=560;const k=S.tx;ev('pointerdown',195,y);S.tx=k;
 for(let n=0;n<40;n++){clk+=1000/60;if(n<4){y-=26;ev('pointermove',195,y)}if(n==LIFT){clk+=4;ev('pointerup',195,y)}G.frame(1/60);
  out.push((n*16.7).toFixed(0).padStart(4)+' '+S.phase.padEnd(5)+' fk '+S.fk.toFixed(2)+' ty '+S.ty.toFixed(2)+' pf '+S.pf.toFixed(3)+' blade '+(S.fy+S.fo).toFixed(3)+' lift '+S.fl.toFixed(3)+' reach '+S.reach.toFixed(2)+' yw '+S.yw.toFixed(2)+' bf '+S.bf.toFixed(3)+' kg '+S.kg.toFixed(2)+' fv '+(S.fv||0).toFixed(2)+' fu '+(S.fu||0).toFixed(2)+' bite '+gl.bite.toFixed(2)+' set '+Math.max(0,gl.set).toFixed(2))}
 return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+os.path.abspath(f)+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
  print(pg.evaluate(JS,LIFT));b.close()
