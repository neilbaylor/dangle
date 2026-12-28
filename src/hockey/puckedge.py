# puckedge.py FILE...: how near the edge of a phone picture (390x844) the puck comes while it is carried or picked up: thumb held, thrown and swept far out to either side. 1 = on the edge, over 1 = out of the picture. Left shot; right is its mirror.
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
J="""()=>{const {S,cam,puck,T}=G;G.R.render=()=>{};const v=new T.Vector3(),o=[];const P=()=>{v.setFromMatrixPosition(puck.matrixWorld).project(cam);return v.x};
const F={still:n=>0,back:n=>n<40?0:.66,fore:n=>n<40?0:-.66,throwfore:n=>n<60?.6:-.7,throwback:n=>n<60?-.6:.7,sweep:n=>.66*Math.sin(n*.12),slow:n=>.66*Math.sin(n*.05)};
for(const pre of [0,1])for(const k in F){let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.ts=1;S.hold=true;S.tx=0;S.ty=0;if(pre){S.wait=true;S._ts=0;G.takeOver();S.hold=true}let a=9,b=-9;for(let n=0;n<150;n++){const x=F[k](pre?n+30:n);if(S.phase=='skate'){S.tx=x;if(S.pre>0)S.pa=1}G.frame(1/60);puck.updateWorldMatrix(true,false);if((!pre&&n>5)||(pre&&S.pre<.3&&n>20)){const q=P();a=Math.min(a,q);b=Math.max(b,q)}}o.push((pre?'pickup ':'carry  ')+k.padEnd(9)+' '+a.toFixed(2)+' to '+b.toFixed(2))}return o}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);R=[]
  for f in sys.argv[1:]:
    s=os.path.abspath(f);dn=f'{os.path.dirname(s)}/dbgpe{os.getpid()}.html';open(dn,'w').write(open(s).read().replace('window.G={S,','window.G={cam,T,puck,takeOver,S,'))
    try:
      pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
      pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000);R.append(pg.evaluate(J));pg.close()
    finally:os.remove(dn)
  for l in zip(*R):print(' | '.join(l))
  b.close()
