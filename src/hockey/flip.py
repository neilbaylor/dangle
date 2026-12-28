# the top glove after a save: turn per frame, with what drives it
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
s=open(f).read().replace('window.G={S,','window.G={T,gTop,poseGear,poseGoalie,S,');open('dbgfl.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':60,'height':90});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgfl.html#still',wait_until='domcontentloaded')
  pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}");print(pg.evaluate("""()=>{const {S,gl,T,gTop,cam}=G,o=[];S.user=true;let sd=9;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const cnt={};for(let n=0;n<14;n++){S.hand=n%2?1:-1;G.reset();S.hold=true;let e=0,q0=null,i=0;while(i++<520){if(S.phase=='skate'){const u=S.t*(2.4+n%5*.9);S.tx=Math.sin(u)*.6;S.ty=n%3?Math.sin(u*.7)*.3:-.1;if(S.pz-gl.z<2+n%4)G.shoot((n%5)/4)}else if(++e>110)break;G.frame(1/60);const m=gTop.h.matrix,p=new T.Vector3(),q=new T.Quaternion(),s=new T.Vector3();m.decompose(p,q,s);if(q0){const a=q.angleTo(q0)*57.3;if(a>9&&S.phase!='skate')o.push('n'+n+' '+S.phase+' frame '+e+' turn '+a.toFixed(0)+' roll '+(gTop.roll||0).toFixed(2)+' tilt '+gTop.tilt.toFixed(2)+' st '+(S.t-gl.st).toFixed(2)+' br '+(S.br||0).toFixed(2))}q0=q}}return o.slice(0,40).join('\\n')}"""))
  b.close()
