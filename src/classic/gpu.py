# what each version asks the phone to draw, plus garbage made per frame
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info','--js-flags=--expose-gc'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':390,'height':760});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    if f=='v39.html': pg.route('**/gloves.js',lambda r:r.fulfill(path='/tmp/m2/gold.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/classic/'+f+'#still',wait_until='domcontentloaded')
    print(f,pg.evaluate("""()=>{const {S,gl,R}=G,o=[];S.user=true;S.hand=1;G.reset();S.hold=true;const I=()=>R.info.render;const add=n=>{G.frame(1/60);o.push(n+': calls '+I().calls+' tris '+(I().triangles/1e3|0)+'k')};
      while(S.pz-gl.z>12)G.step(1/60);add('far');while(S.pz-gl.z>6)G.step(1/60);add('near');
      gc();const m=performance.memory.usedJSHeapSize;let mx=0;for(let i=0;i<60;i++){S.tx=Math.sin(i*.12)*.5;G.step(1/60)}
      G.shoot(.6);for(let i=0;i<6;i++)G.step(1/60);add('shot');for(let i=0;i<20;i++)G.step(1/60);add('stop');
      G.reset();S.hold=true;for(let i=0;i<40;i++)G.frame(1/60);gc();const a=performance.memory.usedJSHeapSize;for(let i=0;i<100;i++)G.frame(1/60);o.push('garbage per frame '+((performance.memory.usedJSHeapSize-a)/1e5).toFixed(1)+' KB');return o.join(' | ')}"""))
  b.close()
