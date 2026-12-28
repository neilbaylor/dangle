# every draw of one frame, pass by pass: what it is, its triangles, and where it hangs in the scene: draws.py FILE [GAP]
import sys
from playwright.sync_api import sync_playwright
gap=float(sys.argv[2]) if len(sys.argv)>2 else 6
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+sys.argv[1]+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""([gap])=>{const R=G.R,S=G.S;S.user=true;G.reset();S.hold=true;S.tx=.3;const r0=R.render;R.render=()=>{};while(S.pz-G.gl.z>gap)G.frame(1/60);R.render=r0;G.frame(1/60);
   const out=[];let pass='';const rb=R.renderBufferDirect;R.renderBufferDirect=function(c,s,g,m,o,grp){const path=[];for(let q=o;q&&path.length<4;q=q.parent)path.push(q.name||q.type[0]+q.id);
     const n=(g.index?g.index.count:g.attributes.position.count)/3*(o.count||1);out.push([pass+(s?'':' shadow'),m.type.replace('Mesh','').replace('Material',''),Math.round(n),o.isSkinnedMesh?'skinned':'',o.isInstancedMesh?'inst'+o.count:'',m.transparent?'transp':'','ro'+o.renderOrder,path.join('<'),'prog'+(R.properties.get(m).currentProgram?.id??'?')].join(' '));return rb.call(this,c,s,g,m,o,grp)};
   R.render=function(s,c){pass=R.getRenderTarget()?'mirror':'main';return r0.call(this,s,c)};G.frame(1e-6);return out.join('\\n')}""",[gap]));b.close()
