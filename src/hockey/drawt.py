# real draw time in the software renderer, alternating: drawt.py OLD NEW
import sys
from playwright.sync_api import sync_playwright
fs=sys.argv[1:]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);P={}
  for f in fs:
    pg=b.new_page(viewport={'width':390,'height':760});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');P[f]=pg
  R={f:{} for f in fs}
  for r in range(7):
    for f in fs:
      o=P[f].evaluate("""()=>{const {S,gl}=G,g=G.R.getContext(),px=new Uint8Array(4),O={};let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.hold=true;S.tx=.4;for(const [k,d] of [['far',18],['mid',9],['near',4]]){const r0=G.R.render;G.R.render=()=>{};while(S.pz-gl.z>d)G.frame(1/60);G.R.render=r0;G.frame(1e-6);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);const t=performance.now();for(let i=0;i<4;i++)G.frame(1e-6);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);O[k]=(performance.now()-t)/4}return O}""")
      for k,v in o.items():R[f][k]=min(v,R[f].get(k,1e9))
  for f in fs:print(f,{k:round(v,1) for k,v in R[f].items()})
