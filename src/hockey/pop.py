# goalie around the release: position of head and body each frame, from several distances
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
s=open(f).read().replace('window.G={S,','window.G={T,head,torso,GG:G,poseGoalie,S,');open('dbgpop.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':60,'height':90});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgpop.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl,T,head,torso}=G,o=[],v=new T.Vector3();S.user=true;for(const d of [14,9,5,3]){G.reset();S.hold=true;while(S.pz-gl.z>d)G.frame(1/60);S.tx=.4;for(let i=0;i<10;i++)G.frame(1/60);G.shoot(.5);let l='from '+d+' m: ',a=null,q=null;for(let i=0;i<46;i++){G.frame(1/60);head.updateWorldMatrix(true,false);v.setFromMatrixPosition(head.matrixWorld);const c=v.clone();if(a){const dv=c.clone().sub(a);if(q){const j=dv.clone().sub(q).length()*1000;if(i<46)l+=(j|0)+(j>25?'!':'')+' '}q=dv}a=c}o.push(l+S.phase+' '+gl.d.toFixed(2))}return o.join('\\n')}"""))
  b.close()
