from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in('v31.html','index.html'):
    s=open(f).read().replace("window.G={S,","window.G={scene,rig,G,crowd,S,");open('dbgt.html','w').write(s)
    pg=b.new_page(viewport={'width':390,'height':760});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgt.html#still',wait_until='domcontentloaded')
    print(f,pg.evaluate("""()=>{G.S.user=true;G.reset();for(let i=0;i<60;i++)G.step(.0167);const R=G.R;R.info.autoReset=false;R.info.reset();G.frame(.001);const t=[R.info.render.triangles,R.info.render.calls];const c=o=>{let n=0;o.traverse(m=>{if(m.isMesh)n+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3*(m.isInstancedMesh?m.count:1)});return n|0};return JSON.stringify({total:t,rig:c(G.rig),goalie:c(G.G),crowd:c(G.crowd)})}"""))
  b.close()
