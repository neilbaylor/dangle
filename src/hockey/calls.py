# what each pass costs: draw calls and triangles in the mirror, the shadow and the main picture, and the biggest meshes
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+sys.argv[1]+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const out=[],R=G.R,gl=R.getContext();let tri=0,calls=0,cur='';const big={};
  const w=n=>{const f=gl[n].bind(gl);gl[n]=(...a)=>{const cnt=n=='drawElements'||n=='drawElementsInstanced'?a[1]:a[2],k=n.endsWith('Instanced')?a[a.length-1]:1;if(a[0]==4){tri+=cnt/3*k}calls++;return f(...a)}};['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'].forEach(w);
  const r0=R.render.bind(R);let sc;R.render=(s,c)=>{sc=s;const t0=tri,c0=calls;r0(s,c);out.push(cur+(R.getRenderTarget()?' mirror':' main+shadow')+' tris '+Math.round((tri-t0)/1000)+'k calls '+(calls-c0))};
  G.S.user=true;G.reset();G.S.hold=true;const go=g=>{R.render=()=>{};while(G.S.pz-G.gl.z>g)G.frame(1/60)};const R2=R.render;
  for(const g of [20,12,6,3]){const keep=R2;R.render=()=>{};while(G.S.pz-G.gl.z>g)G.frame(1/60);R.render=keep;cur='gap '+g+':';G.frame(1/60)}
  const m=[];sc.traverseVisible(o=>{if(o.isMesh||o.isPoints){const n=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3*(o.count||1);m.push([Math.round(n),o.castShadow?'casts':'',o.material.type,o.name||'',o.isInstancedMesh?'inst '+o.count:'',o.parent?.name||''])}});m.sort((a,b)=>b[0]-a[0]);
  return out.join('\\n')+'\\n'+m.slice(0,22).map(x=>x.join(' ')).join('\\n')}"""));b.close()
