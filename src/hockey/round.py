# how round the badge is on screen (height / width, 1 = round), and where it sits: round.py FILE
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
open('dbgr.html','w').write(open(f).read().replace("window.G={S,","window.G={board,camera:cam,T,S,"))
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for w,h in((390,760),(375,667),(430,932),(412,915),(844,390)):
    pg=b.new_page(viewport={'width':w,'height':h});pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgr.html#still',wait_until='domcontentloaded')
    print(w,h,pg.evaluate("""([w,h])=>{const {S,gl,T}=G,o=[],c=G.camera;G.R.render=(s,k)=>{s.updateMatrixWorld();k.updateMatrixWorld()};const m=()=>{const M=G.board.m;let a=[1e9,-1e9,1e9,-1e9];for(let i=0;i<60;i++){const v=new T.Vector3(Math.cos(i/60*6.283)*1.5,Math.sin(i/60*6.283)*1.5,.03).applyMatrix4(M.matrixWorld).project(c),x=(v.x+1)/2*w,y=(1-v.y)/2*h;a=[Math.min(a[0],x),Math.max(a[1],x),Math.min(a[2],y),Math.max(a[3],y)]}return ((a[3]-a[2])/(a[1]-a[0])).toFixed(2)+' top'+a[2].toFixed(0)+' w'+(a[1]-a[0]).toFixed(0)};
     for(let i=0;i<200;i++)G.frame(1/60);o.push('title '+m());S.user=true;G.reset();S.hold=true;for(const g of [23,18,13,9]){S.tx=Math.sin(g)*.6;while(S.pz-gl.z>g)G.frame(1/60);o.push(g+'m '+m())}return o.join(' | ')}""",[w,h]));pg.close()
  b.close()
import os;os.remove('dbgr.html')
