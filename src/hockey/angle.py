# draws and triangles while swinging out wide, not just straight in: angle.py FILE...
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':390,'height':760});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
    print(f,pg.evaluate("""()=>{const R=G.R,g=R.getContext();let tri=0,calls=0;for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){g[n]=(...a)=>{const c=n.startsWith('drawElements')?a[1]:a[2],k=n.endsWith('Instanced')?a[a.length-1]:1;if(a[0]==4)tri+=c/3*k;calls++}}
     const {S,gl}=G,o=[];S.user=true;for(const [k,tx] of [['straight',.1],['swing out',.65],['other way',-.65]]){G.reset();S.hold=true;S.tx=.1;const r0=R.render;R.render=()=>{};while(S.pz-gl.z>16)G.frame(1/60);S.tx=tx;S.ov=k=='straight'?0:.42;for(const d of [9,5,3]){R.render=()=>{};while(S.pz-gl.z>d&&S.phase=='skate')G.frame(1/60);R.render=r0;tri=calls=0;G.frame(1/60);o.push(k+' '+d+' m: '+calls+' draws '+(tri/1e3|0)+'k')}}return o.join(' | ')}"""))
  b.close()
