# shots from beside the net: how often do they go in, by how far out the puck is when it is held wide? sharpodds.py FILE [n]
# each line twice: as built (SHARP), and with the rule off
import sys,os
from playwright.sync_api import sync_playwright
f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 200
JS=r"""(N)=>{const {S,gl}=G,out=[],R=Math.random;S.user=true;const st=()=>{G.step(1/60)},pc=x=>(100*x).toFixed(0).padStart(3)+'%';
 const play=(g,how)=>{G.reset();S.hold=true;gl.mem.length=0;gl.spots.length=0;gl.lean=gl.high=0;const d=R()<.5?1:-1;S.hand=R()<.5?1:-1;S.tx=.66*d;S.ov=.3;let n=0;while(S.phase=='skate'&&S.pz-gl.z>g&&n++<900)st();if(S.phase!='skate')return [0,0,0];
  G.shoot(.3+R()*.6,how=='far'?-d*.8:how=='near'?d*.8:0);const o=S.shot.sharp,k=S.shot.iron?1:0;n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<400)st();return [S.phase=='goal'?1:0,o,k]};
 const L0=Object.assign({},G.SHARP);
 for(const g of [3.5,2.6,2.0,1.6,1.3,1.0,0.8])for(const how of ['far','plain']){const r=[];for(const on of [1,0]){Object.assign(G.SHARP,on?L0:{a:-2,b:-1,most:0});let a=0,o=0,k=0,m=0;for(let i=0;i<N;i++){const [x,y,z]=play(g,how);a+=x;o+=y;k+=z;m++}r.push(pc(a/m)+(on?' (sharp '+(o/m).toFixed(2)+', off the frame '+pc(k/m)+')':''))}Object.assign(G.SHARP,L0);out.push((g.toFixed(1)+' m out, held wide, '+(how=='far'?'aimed far side':'plain flick')).padEnd(40)+' goals '+r[0].padEnd(38)+' rule off '+r[1])}
 return out.join('\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(0);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+os.path.abspath(f)+'#still',wait_until='domcontentloaded');pg.wait_for_function("window.G&&G.S");print(pg.evaluate(JS,N));b.close()
