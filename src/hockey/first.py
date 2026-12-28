# the first of everything in a fresh page: script time of the opening frames of the first rush, the first shot, stop, goal and save: first.py FILE...  (a short rest after each frame, as on a real screen, or the drawing queue fills up and the wait shows as script)
import sys,re
from playwright.sync_api import sync_playwright
fs=sys.argv[1:]
J="""async([kind])=>{const rest=()=>new Promise(r=>setTimeout(r,7));const {S,gl,R}=G,g=R.getContext();const D=[];const f=(n)=>{const t=performance.now();G.frame(1/60);D.push([performance.now()-t,n,S.phase])};
 for(let i=0;i<30;i++){f('title');await rest()}S.user=true;let t=performance.now();G.reset();D.push([performance.now()-t,'reset','']);S.hold=true;let i=0;while(S.pz-gl.z>6){S.tx=Math.sin(i++*.13)*.55;f('skate'+i);await rest()}
 if(kind=='goal'){gl.x=-.88;gl.v=-1;gl.set=0}t=performance.now();G.shoot(.75,kind=='goal'?.84:0);D.push([performance.now()-t,'shoot','']);if(kind=='save')gl.blind=0;for(let i=0;i<110;i++){if(kind=='goal'&&i<20)gl.x=-.88;f('after'+i);await rest()}
 const m=a=>a.sort((x,y)=>x-y)[a.length>>1];const w=p=>{const L=D.filter(p);return L.sort((a,b)=>b[0]-a[0]).slice(0,4).map(x=>x[0].toFixed(1)+' '+x[1]+'/'+x[2]).join(', ')};
 return {phase:S.phase,title:w(x=>x[1]=='title'),skate:w(x=>/^skate|reset/.test(x[1])),after:w(x=>/^after|shoot/.test(x[1]))}}"""
with sync_playwright() as p:
  R={}
  for r in range(3):
    for f in fs:
      for kind in('goal','save'):
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
        pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
        P0=pg.evaluate("()=>{const t=performance.now();if(G.rehearsal)for(const _ of G.rehearsal());const e=performance.now()-t;G.frame(1e-5);const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{};return e.toFixed(0)}");pg.wait_for_timeout(700)
        o=pg.evaluate(J,[kind]);print(f,kind,'rehearsal',P0,'ms',o,flush=True);b.close()
