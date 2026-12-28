import sys,collections
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(sys.argv[1]).read();open('dbg.html','w').write(s)
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbg.html#still',wait_until='domcontentloaded')
  pg.evaluate("()=>{const S=G.S;S.user=true;G.reset();S.hold=true;for(let i=0;i<40;i++)G.step(.0167);G.frame(.0001);const gl=G.R.getContext();gl.drawElements=gl.drawElementsInstanced=gl.drawArrays=()=>{}}")
  c=pg.context.new_cdp_session(pg);c.send('Profiler.enable');c.send('Profiler.setSamplingInterval',{'interval':200});c.send('Profiler.start')
  print(pg.evaluate("()=>{const t=performance.now();for(let i=0;i<400;i++){if(i%40==0)G.S.bz=17;G.frame(.004)}return (performance.now()-t)/400}"))
  r=c.send('Profiler.stop')['profile'];n={x['id']:x for x in r['nodes']};t=collections.Counter()
  for i,d in zip(r['samples'],r['timeDeltas']):
    f=n[i]['callFrame'];t[(f['functionName'],f['url'][-9:],f['lineNumber']+1)]+=d
  for k,v in t.most_common(24):print(round(v/400000,3),k)
  print(pg.evaluate("""()=>{const o=[];let t=0;G.R.info.autoReset=false;return ''}"""))
  b.close()
