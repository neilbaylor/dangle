# where script time goes during the shot and stop only, for two versions
import sys,collections
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
    pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}")
    cd=pg.context.new_cdp_session(pg);cd.send('Profiler.enable');cd.send('Profiler.setSamplingInterval',{'interval':200})
    run="""(N)=>{const {S,gl}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;let T=0,n=0;for(let r=0;r<N;r++){G.reset();S.hold=true;while(S.pz-gl.z>5)G.step(1/60);S.tx=-.4;for(let i=0;i<8;i++)G.frame(1/60);G.shoot(.6);const t=performance.now();for(let i=0;i<26;i++){G.frame(1/60);n++}T+=performance.now()-t}return (T/n).toFixed(3)+' ms per frame'}"""
    pg.evaluate(run,15);cd.send('Profiler.start');r=pg.evaluate(run,60);pr=cd.send('Profiler.stop')['profile'];nn={x['id']:x for x in pr['nodes']};c=collections.Counter()
    for i,d in zip(pr['samples'],pr['timeDeltas']):
      cf=nn[i]['callFrame'];c[(cf['functionName'] or 'anon')+('' if 'three' in cf['url'] else ':'+str(cf['lineNumber']+1))]+=d
    L=collections.Counter()
    for x in pr['nodes']:
      if 'three' in x['callFrame']['url']: continue
      for k in x.get('positionTicks',[]): L[k['line']]+=k['ticks']
    src=open(f).read().split('\n');print('\n'.join(f'{n} {l}: {src[l-1].strip()[:110]}' for l,n in L.most_common(28)))
    print(f,r,[(k,round(v/1000)) for k,v in c.most_common(14)]);pg.close()
  b.close()
