# script time per frame by function once everything is warmed up, drawing left out: where.py FILE... (microseconds a frame, readable three.js names)
import sys,collections
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
    pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{};G.S.user=true}")
    J="()=>{const {S}=G;let n=0;for(let r=0;r<16;r++){G.reset();S.hold=true;while(S.phase=='skate'&&S.pz-G.gl.z>4){S.tx=Math.sin(n*.13)*.5;G.frame(1/60);n++}G.shoot(.6);for(let i=0;i<50;i++){G.frame(1/60);n++}}return n}"
    pg.evaluate(J);pg.wait_for_timeout(500);c=pg.context.new_cdp_session(pg);c.send('Profiler.enable');c.send('Profiler.setSamplingInterval',{'interval':200});c.send('Profiler.start');n=pg.evaluate(J)
    pr=c.send('Profiler.stop')['profile'];N={x['id']:x for x in pr['nodes']};T=collections.Counter()
    for i,d in zip(pr['samples'],pr['timeDeltas']):
      k=N[i]['callFrame'];T[(k['functionName'] or '?')+':'+str(k['lineNumber']+1)]+=d
    for k in list(T):
      if k.startswith('(idle)'):del T[k]
    print('==',f,'total',round(sum(T.values())/n),'us a frame');print('  '.join(f'{k} {v/n:.0f}' for k,v in T.most_common(int(__import__("os").environ.get("TOP","34")))));pg.close()
  b.close()
