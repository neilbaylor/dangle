# goalie around the release: position of head and body each frame, from several distances
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
s=open(f).read().replace('window.G={S,','window.G={T,head,torso,GG:G,poseGoalie,S,');open('dbgpop.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':60,'height':90});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgpop.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl,T,head,torso}=G,o=[],v=new T.Vector3();S.user=true;for(const n of [3,8]){S.hand=n%2?1:-1;G.reset();S.hold=true;let i=0,e=0,a=null,q=null,l='';while(i++<520){if(S.phase=='skate'){const u=S.t*(2.4+n%5*.9);S.tx=Math.sin(u)*.6;S.ty=n%3?Math.sin(u*.7)*.3:-.1;if(S.pz-gl.z<2+n%4)G.shoot((n%5)/4)}else if(++e>40)break;const b4=S.phase;G.step(1/60);G.poseGoalie(S.t);head.updateWorldMatrix(true,false);v.setFromMatrixPosition(head.matrixWorld);const c=v.clone();if(a){const dv=c.clone().sub(a);if(q){const j=dv.clone().sub(q).length()*1000;if(e)l+=e+':'+(j|0)+' vd'+gl.vis.d.toFixed(2)+' d'+gl.d.toFixed(2)+' r'+gl.vis.reach.toFixed(2)+' x'+gl.x.toFixed(2)+' h'+gl.vis.hunch.toFixed(2)+' dt'+(S.dt*1000|0)+S.phase[1]+' ; '}q=dv}a=c}o.push(l)}return o.join('\\n')}"""))
  b.close()
