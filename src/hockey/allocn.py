# who makes garbage, with readable three.js names: allocn.py FILE
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760})
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+sys.argv[1]+'#still',wait_until='domcontentloaded')
  pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{};G.S.user=true;G.reset();G.S.hold=true;for(let i=0;i<60;i++)G.frame(1/60)}")
  J="()=>{const {S}=G;let n=0;for(let r=0;r<8;r++){G.reset();S.hold=true;while(S.phase=='skate'&&S.pz-G.gl.z>4){S.tx=Math.sin(n*.13)*.5;G.frame(1/60);n++}G.shoot(.6);for(let i=0;i<50;i++){G.frame(1/60);n++}}return n}"
  pg.evaluate(J);pg.wait_for_timeout(500)
  c=pg.context.new_cdp_session(pg);c.send('HeapProfiler.enable');c.send('HeapProfiler.startSampling',{'samplingInterval':512,'includeObjectsCollectedByMajorGC':True,'includeObjectsCollectedByMinorGC':True})
  n=pg.evaluate(J)
  pr=c.send('HeapProfiler.stopSampling')['profile'];T={}
  def w(o,par=''):
    f=o['callFrame'];k=(f['functionName'] or '?')+' '+f['url'].split('/')[-1]+':'+str(f['lineNumber']+1)
    kk=k+'  <- '+par if (f['functionName'] in('V','sort','hypot','random','','push','slice','map','filter','forEach','set','clone','copy') or f['lineNumber']<1) else k
    T[kk]=T.get(kk,0)+o['selfSize']
    for x in o['children']:w(x,k)
  w(pr['head']);tot=sum(T.values());print(f'{tot/n/1024:.1f} KB a frame over {n}')
  # what kind of thing: 12 bytes is a boxed fraction (only this engine makes those; an iPhone keeps fractions in place), anything else is a real object, list or function
  import math;ID={};Z={}
  def w2(o,par=''):
    f=o['callFrame'];k=(f['functionName'] or '?')+' '+f['url'].split('/')[-1]+':'+str(f['lineNumber']+1)
    ID[o['id']]=k+'  <- '+par if (f['functionName'] in('V','sort','hypot','random','','push','slice','map','filter','forEach','set','clone','copy') or f['lineNumber']<1) else k
    for x in o['children']:w2(x,k)
  w2(pr['head']);num=obj=0
  for q in pr['samples']:
    by=q['size'];sz=next(r for r in range(4,1<<20,4) if r/(1-math.exp(-r/512))>=by-.6);z=Z.setdefault(ID[q['nodeId']],{});z[sz]=z.get(sz,0)+by
    if sz==12:num+=by
    else:obj+=by
  print(f'boxed fractions {num/n/1024:.1f} KB a frame, real objects {obj/n/1024:.1f} KB a frame')
  for k,v in sorted(T.items(),key=lambda z:-z[1])[:int(sys.argv[2]) if len(sys.argv)>2 else 60]:
    z=Z.get(k,{});o=sum(b for s_,b in z.items() if s_!=12)
    print(f'{v/n/1024:7.2f}  objects {o/n:6.0f} B  {k}   sizes:',' '.join(f'{s_}:{b/n:.0f}' for s_,b in sorted(z.items(),key=lambda x:-x[1])[:5]))
  b.close()
