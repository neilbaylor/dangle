# script time per frame of two versions, taken turn about in short bursts so other work on the box hits both alike: abspeed.py a.html b.html [rounds]
import sys
from playwright.sync_api import sync_playwright
F=sys.argv[1:3];N=int((sys.argv+['']*2)[3] or 10)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);P=[]
  for f in F:
    pg=b.new_context(viewport={'width':390,'height':760}).new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
    pg.evaluate("""()=>{const g=G.R.getContext();window.dc=0;for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])g[n]=()=>{dc++};g.clear=()=>{};window.D={skate:[],shot:[],stop:[]};window.C=[];
     window.go=(keep)=>{const {S,gl}=G;S.user=true;S.hand=1;G.reset();S.hold=true;let post=0;while(post<90){if(S.phase=='skate'){S.tx=Math.sin(S.t*4)*.55;if(S.pz-gl.z<4)G.shoot(.6)}else post++;const k=S.phase=='skate'?'skate':post<25?'shot':'stop';dc=0;const t=performance.now();G.frame(1/60);if(keep)D[k].push(performance.now()-t),C.push(dc)}}}""");P.append(pg)
  for r in range(N+2):
    for pg in (P if r%2 else P[::-1]): pg.evaluate("k=>go(k)",r>1)
  for f,pg in zip(F,P): print(f,pg.evaluate("()=>Object.keys(D).map(k=>{const a=D[k].sort((x,y)=>x-y);const n=a.length*.8|0;return k+' mean80 '+(a.slice(0,n).reduce((x,y)=>x+y)/n).toFixed(3)+' med '+a[a.length>>1].toFixed(2)+' p90 '+a[a.length*.9|0].toFixed(2)}).join(' | ')+' | draws '+(C.reduce((a,b)=>a+b)/C.length).toFixed(1)"))
  b.close()
