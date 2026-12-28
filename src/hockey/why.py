import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
s=open(f).read().replace('window.G={S,','window.G={poseGoalie,S,').replace("        if (hit) {\n          const gv","        window.LOG&&LOG.push([touch?'body':a<.33&&y<mix(1.5,1.12,d)?'core':y<.34&&a<mix(.33,.95,d)?'padzone':'hand',x,y,d,gl.hL.x,gl.hL.y,gl.hR.x,gl.hR.y,gl.v,gl.z,hit]);\n        if (hit) {\n          const gv")
open('dbgy.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgy.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;const st=()=>{G.step(1/60);G.poseGoalie(S.t)};for(const [nm,fl] of [['low',.05],['mid',.45],['high',.95]]){for(const g of [5,8]){window.LOG=[];for(let i=0;i<40;i++){gl.mem.length=0;gl.spots.length=0;G.reset();S.hold=true;S.tx=0;while(S.pz-gl.z>g)st();G.shoot(fl,(i%2?1:-1)*.75);let n=0;while(S.phase=='shot'&&n++<200)st()}
    const c={};for(const l of LOG)c[l[0]]=(c[l[0]]||0)+1;const m=k=>(LOG.reduce((a,l)=>a+Math.abs(l[k]),0)/LOG.length).toFixed(2);out.push(nm+' from '+g+'m: '+JSON.stringify(c)+' puck off him '+m(1)+' at height '+m(2)+' | down '+m(3)+' glove '+m(4)+','+m(5)+' blocker '+m(6)+','+m(7)+' out '+m(9)+' late '+gl.late.toFixed(2))}}return out.join('\\n')}"""));b.close()
import os;os.remove('dbgy.html')
