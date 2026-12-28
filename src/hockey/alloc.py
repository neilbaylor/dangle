# who makes garbage: sampled allocations by function: alloc.py FILE
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760})
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+sys.argv[1]+'#still',wait_until='domcontentloaded')
  pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{};G.S.user=true;G.reset();G.S.hold=true;for(let i=0;i<60;i++)G.frame(1/60)}")
  J="()=>{const {S}=G;let n=0;for(let r=0;r<8;r++){G.reset();S.hold=true;while(S.phase=='skate'&&S.pz-G.gl.z>4){S.tx=Math.sin(n*.13)*.5;G.frame(1/60);n++}G.shoot(.6);for(let i=0;i<50;i++){G.frame(1/60);n++}}return n}"
  pg.evaluate(J);pg.wait_for_timeout(500)
  c=pg.context.new_cdp_session(pg);c.send('HeapProfiler.enable');c.send('HeapProfiler.startSampling',{'samplingInterval':512,'includeObjectsCollectedByMajorGC':True,'includeObjectsCollectedByMinorGC':True})
  n=pg.evaluate(J)
  pr=c.send('HeapProfiler.stopSampling')['profile'];T={}
  def w(o):
    f=o['callFrame'];k=(f['functionName'] or '?')+' '+f['url'].split('/')[-1]+':'+str(f['lineNumber']+1);T[k]=T.get(k,0)+o['selfSize']
    for x in o['children']:w(x)
  w(pr['head']);tot=sum(T.values());print(f'{tot/n/1024:.1f} KB a frame over {n}')
  for k,v in sorted(T.items(),key=lambda z:-z[1])[:26]:print(f'{v/n/1024:7.2f}  {k}')
  b.close()
