# inview.py FILE...: how near the edge of a narrow phone (390x844) the puck gets while it is on the stick: thumb held at each end, swept, and wandering; both hands. 100% = the edge of the screen.
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
J="""()=>{const {S,gl,cam,puck,T}=G;G.R.render=()=>{};const v=new T.Vector3(),out=[];let sd=9;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;
for(const hand of [1,-1]){const r={};for(const [name,fn] of [['held far forehand',n=>-.66],['held far backhand',n=>.66],['swept',n=>.66*Math.sin(n*.2)],['wandering',null]]){let fore=0,back=0,rest=0,nr=0,x=0;
 for(let k=0;k<4;k++){S.user=true;S.hand=hand;G.reset();S.hold=true;let n=0;while(S.phase=='skate'&&S.pz-gl.z>3.2&&n<400){if(fn)S.tx=fn(n)*hand;else{if(n%9==0)x=Math.max(-.66,Math.min(.66,x+(rnd()-.5)));S.tx=x}S.ov=name.startsWith('held')?.3:0;G.frame(1/60);n++;cam.updateMatrixWorld();v.copy(puck.position);puck.parent.localToWorld(v);v.project(cam);const u=v.x*hand;fore=Math.min(fore,u);back=Math.max(back,u)}}
 out.push(`hand ${hand} ${name}: forehand side ${(-fore*100).toFixed(0)}%  backhand side ${(back*100).toFixed(0)}%`)}
 {S.user=true;S.hand=hand;G.reset();S.hold=true;S.tx=0;let a=0,n=0;for(let i=0;i<150;i++){G.frame(1/60);if(i>30){cam.updateMatrixWorld();v.copy(puck.position);puck.parent.localToWorld(v);v.project(cam);a+=v.x*hand;n++}}out.push(`hand ${hand} thumb in the middle: puck on average ${(-a/n*100).toFixed(0)}% of the way from the middle of the screen to its forehand edge`)}}
return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    dn=f'dbgiv{os.getpid()}.html';open(D+'/'+dn,'w').write(open(D+'/'+f).read().replace('window.G={S,','window.G={cam,puck,T,S,'))
    pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+D+'/'+dn+'#still',wait_until='domcontentloaded');print('==',f);print(pg.evaluate(J));pg.close();os.remove(D+'/'+dn)
  b.close()
