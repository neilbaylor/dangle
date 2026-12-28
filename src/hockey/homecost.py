# what the opening screen's camera costs along its path: draw calls and triangles per frame, and the script's own time.  homecost.py [words after #, e.g. cam-d] [seconds to cover] [classic]
import sys
from playwright.sync_api import sync_playwright
w=sys.argv[1] if len(sys.argv)>1 else '';T=float(sys.argv[2]) if len(sys.argv)>2 else 11;D='/home/claude/classic/' if len(sys.argv)>3 else '/home/claude/hockey/'
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+D+'index.html#still'+('-'+w if w else ''),wait_until='domcontentloaded');pg.wait_for_function("window.G&&G.R");pg.wait_for_timeout(1500)
  r=pg.evaluate("""(T)=>{const R=G.R,gl=R.getContext();let tri=0,calls=0;
  const w=n=>{const f=gl[n].bind(gl);gl[n]=(...a)=>{const cnt=n=='drawElements'||n=='drawElementsInstanced'?a[1]:a[2],k=n.endsWith('Instanced')?a[a.length-1]:1;if(a[0]==4)tri+=cnt/3*k;calls++;return f(...a)}};['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'].forEach(w);
  const out=[],r0=R.render;for(let i=0;i<60;i++){R.render=()=>{};G.frame(1/60)}
  const n=12;for(let j=0;j<n;j++){R.render=()=>{};const steps=Math.round(T/n*60);const t0=performance.now();for(let i=0;i<steps;i++)G.frame(1/60);const ms=(performance.now()-t0)/steps;R.render=r0;tri=0;calls=0;G.frame(1/60);out.push([+(G.S.t).toFixed(1),calls,Math.round(tri/1000),+ms.toFixed(3),G.cam?+G.cam.position.y.toFixed(1):0])}
  return out}""",T)
  print(w or 'now',D[-8:-1]);print(' t(s) calls tris(k) script(ms) camY')
  for x in r: print('%5s %5d %6d %8.3f %5s'%tuple(x))
  print('worst calls',max(x[1] for x in r),'worst tris',max(x[2] for x in r),'k  mean script %.3f ms'%(sum(x[3] for x in r)/len(r)))
  b.close()
