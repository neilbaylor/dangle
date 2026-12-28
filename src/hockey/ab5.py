from playwright.sync_api import sync_playwright
src=open('index.html').read()
V={'now':[]}
import statistics as st
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  P={}
  files={'previous':open('v31.html').read()}
  for k,r in V.items():
    s=src;ok=True
    for a,c in r:
      if a not in s: print('skip',k,a[:40]);ok=False;break
      s=s.replace(a,c)
    if ok: files[k]=s
  for k,s in files.items():
    open('ab.html','w').write(s);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    pg.goto('file:///home/claude/hockey/ab.html#still',wait_until='domcontentloaded');pg.evaluate("G.S.user=true;G.reset();G.S.hold=true;for(let i=0;i<60;i++)G.step(.0167);0");P[k]=pg
  T={k:[] for k in P}
  for r in range(8):
    for k,pg in P.items(): T[k].append(pg.evaluate("()=>{const gl=G.R.getContext(),px=new Uint8Array(4);const t=performance.now();for(let i=0;i<5;i++){G.frame(.001);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)}return (performance.now()-t)/5}"))
  for k,v in T.items(): print(f'{k:18}{st.median(v):6.0f} ms')
  b.close()
