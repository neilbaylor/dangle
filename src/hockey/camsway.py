# camsway.py FILE...: how far and how sharply the eye moves sideways with the thumb (mm): range, largest step in a frame, rms change of step between frames
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
J="""()=>{const {S,gl,cam}=G;G.R.render=()=>{};const out=[];const T_={still:n=>0,'sweep 0.7/s':n=>Math.sin(n*.075)*.5,'sweep 1.5/s':n=>Math.sin(n*.16)*.55,'flicks 2.7/s':n=>(n/11|0)%2?.6:-.6,'far forehand and back':n=>n<40?0:n<80?-.66:0};
for(const hand of[1,-1])for(const k in T_){S.user=true;S.hand=hand;G.reset();S.hold=true;const A=[];for(let n=0;n<150;n++){S.tx=T_[k](n)*hand;G.frame(1/60);if(S.phase!='skate')break;if(n>20)A.push(cam.position.x*1e3)}
let s=0,m=0;for(let i=2;i<A.length;i++){const d=A[i]-2*A[i-1]+A[i-2];s+=d*d;m=Math.max(m,Math.abs(A[i]-A[i-1]))}out.push(`hand ${hand} ${k.padEnd(22)} range ${(Math.max(...A)-Math.min(...A)).toFixed(0)}  largest step ${m.toFixed(1)}  rms change of step ${Math.sqrt(s/(A.length-2)).toFixed(2)}`)}return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    dn=f'dbgcs{os.getpid()}.html';open(D+'/'+dn,'w').write(open(D+'/'+f).read().replace('window.G={S,','window.G={cam,S,'))
    pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+D+'/'+dn+'#still',wait_until='domcontentloaded');print('==',f);print(pg.evaluate(J));pg.close();os.remove(D+'/'+dn)
  b.close()
