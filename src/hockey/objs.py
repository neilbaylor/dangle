# every object drawn, by pass: objs.py FILE GAP
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760})
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+sys.argv[1]+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""g=>{const R=G.R,o=[],S=G.S;S.user=true;G.reset();S.hold=true;const r0=R.render.bind(R);R.render=()=>{};while(S.pz-G.gl.z>g)G.frame(1/60);R.render=r0;G.frame(1/60);
   const b0=R.renderBufferDirect.bind(R);const path=x=>{let s='';while(x&&x.parent){s=(x.parent.children.indexOf(x))+'/'+s;x=x.parent}return s};
   R.renderBufferDirect=(c,s,ge,m,ob,gr)=>{o.push([R.getRenderTarget()?(m.isMeshDepthMaterial?'shadow':'mirror'):'main',path(ob),m.type.replace('Material',''),m.transparent?'T':'',ob.renderOrder,((ge.index?.count??ge.attributes.position.count)/3|0)*(ob.count||1),m.map?'map':'',ob.material==m?'':''].join(' '));b0(c,s,ge,m,ob,gr)};G.frame(1/60);return o.join('\\n')}""",float(sys.argv[2])));b.close()
