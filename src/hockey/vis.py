import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760})
  s=open('index.html').read().replace('window.G={S,','window.G={T,cam,groups,far,scene,S,').replace('T,cam,groups,far,scene,S,gl,cam','T,groups,far,scene,S,gl,cam');open('dbgv.html','w').write(s)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgv.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl,T,cam,groups}=G,o=[];S.user=true;G.reset();S.hold=true;const w=n=>{const f=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));o.push(n+' '+groups.map(g=>{let v=0;const c=g.B.count;for(let i=0;i<c;i++){const l=g.L[i];if(f.intersectsSphere(new T.Sphere(new T.Vector3(l[0],l[1]+.5,l[2]),.9)))v++}return v+'/'+c+'/'+g.L.length}).join('  '))};
   for(const g of [24,18,12,6,3]){while(S.pz-gl.z>g)G.frame(1/60);w('gap '+g)}G.shoot(.5);for(let i=0;i<60;i++)G.frame(1/60);w('after');o.push(groups.map(g=>[Math.min(...g.L.map(l=>l[0])),Math.max(...g.L.map(l=>l[0])),Math.min(...g.L.map(l=>l[2])),Math.max(...g.L.map(l=>l[2]))].map(x=>x.toFixed(0))+'').join(' | '));return o.join('\\n')}"""));b.close()
