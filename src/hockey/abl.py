from playwright.sync_api import sync_playwright
s=open('index.html').read().replace("window.G={S,","window.G={Q,scene,world,crowd,stands,G,rig,ice,iceU,shade,snowM,sun,cam,draw,S,");open('dbg.html','w').write(s)
V={'all':'','noRefl':'G.Q.refl=false','noCrowd':'G.K=[G.crowd]','noStands':'G.K=[G.stands]','noGoalie':'G.K=[G.G]','noRig':'G.K=[G.rig]','noIce':'G.K=[G.ice]','noShadow':'G.R.shadowMap.enabled=false;G.sun.castShadow=false','noInk':'G.ink=1'}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  P={}
  for k,v in V.items():
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.8);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded')
    pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>6)G.step(.0167);"+v+""";{const o=G.R.render.bind(G.R);G.R.render=(s,c)=>{if(G.K)G.K.forEach(k=>k.visible=false);if(G.ink)c.layers.disable(1);o(s,c)}};0""");P[k]=pg
  import statistics as st;T={k:[] for k in P}
  for r in range(6):
    for k,pg in P.items():T[k].append(pg.evaluate("()=>{const gl=G.R.getContext(),px=new Uint8Array(4);const t=performance.now();for(let i=0;i<3;i++){G.frame(.0001);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)}return (performance.now()-t)/3}"))
  for k,t in T.items():print(k,round(st.median(t)))
  b.close()
