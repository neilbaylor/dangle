# fair comparison on a busy machine: many short alternating bursts, keep the fastest quarter of each
import sys
from playwright.sync_api import sync_playwright
fs=sys.argv[1:]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);P={}
  for f in fs:
    pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    if f=='v44.html': pg.route('**/gloves.js',lambda r:r.fulfill(path='/home/claude/hockey/gloves_old.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
    pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}");P[f]=pg
  J="""()=>{const {S,gl}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;const O={};const m=(k,n)=>{const t=performance.now();for(let i=0;i<n;i++)G.frame(1/60);O[k]=(performance.now()-t)/n};G.reset();S.hold=true;while(S.pz-gl.z>14)G.step(1/60);S.tx=.5;m('skate far',20);while(S.pz-gl.z>7.5)G.step(1/60);S.tx=-.4;m('skate near',14);G.shoot(.6);m('shot',18);m('stop',26);return O}"""
  R={f:{} for f in fs}
  for r in range(70):
    for f in fs:
      for k,v in P[f].evaluate(J).items(): R[f].setdefault(k,[]).append(v)
  for f in fs: print(f.ljust(11),'  '.join(f"{k} {sum(sorted(v[10:])[:15])/15:.2f}ms" for k,v in R[f].items()))
  b.close()
