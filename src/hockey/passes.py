# triangles and draw calls per pass (shadow, mirror, main), biggest meshes in each, texture and target sizes
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
s=open(f).read().replace('window.G={S,','window.G={scene,cam,T,S,');open('dbgp.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1)
  pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgp.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl,R,scene}=G,o=[];const g=R.getContext();let pass=[],cur=null;const bf=g.bindFramebuffer.bind(g);g.bindFramebuffer=(t,f)=>{cur={n:0,c:0,vp:null};pass.push(cur);bf(t,f)};const vp=g.viewport.bind(g);g.viewport=(...a)=>{if(cur)cur.vp=a.slice(2).join('x');vp(...a)};
   for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){const q=g[k].bind(g);g[k]=(...a)=>{const n=k=='drawElements'?a[1]:k=='drawArrays'?a[2]:k=='drawElementsInstanced'?a[1]*a[4]:a[2]*a[3];if(cur){cur.n+=n/3;cur.c++}q(...a)}}
   S.user=true;G.reset();S.hold=true;for(const d of [14,7,3]){while(S.pz-gl.z>d)G.step(1/60);pass=[];G.frame(1/60);o.push('gap '+d+': '+pass.filter(p=>p.c).map(p=>p.vp+' '+p.c+' calls '+(p.n/1e3).toFixed(0)+'k').join(' | '))}
   const L=[];scene.traverse(m=>{if(m.isMesh&&m.visible){let v=true,q=m;while(q){v=v&&q.visible;q=q.parent}if(!v)return;const g=m.geometry,n=(g.index?g.index.count:g.attributes.position.count)/3*(m.isInstancedMesh?m.count:1);L.push([n|0,m.castShadow?'cast':'',m.material.type,m.material.transparent?'transp':'',m.name||(m.parent&&m.parent.name)||'',m.isInstancedMesh?'inst '+m.count:''].join(' '))}});L.sort((a,b)=>parseInt(b)-parseInt(a));o.push(L.slice(0,26).join('\\n'));o.push('textures '+R.info.memory.textures+' geoms '+R.info.memory.geometries+' programs '+R.info.programs.length);return o.join('\\n')}"""))
  b.close()
