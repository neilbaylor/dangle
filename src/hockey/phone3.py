# real game loop with the processor slowed to phone speed (GPU work stubbed): how many frames miss 60 fps, and where the time goes
import sys,collections
from playwright.sync_api import sync_playwright
rate=float(sys.argv[1])
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[2:]:
    s=open(f).read()
    import re
    s=re.sub(r"window\.G=\{S,","window.G={S,",s)
    s=s.replace("requestAnimationFrame(function loop(t)","requestAnimationFrame(window.LP=function loop(t)")
    open('dbgp.html','w').write(s)
    pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    if f in('v31.html','v32.html','v34.html','v35.html','v36.html','v37.html'): pg.route('**/gloves.js',lambda r:r.fulfill(path='/tmp/gold.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgp.html#still',wait_until='domcontentloaded')
    cd=pg.context.new_cdp_session(pg);cd.send('Emulation.setCPUThrottlingRate',{'rate':rate})
    cd.send('Profiler.enable');cd.send('Profiler.setSamplingInterval',{'interval':1000})
    pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}")
    cd.send('Profiler.start')
    r=pg.evaluate("""()=>new Promise(R=>{const {S,gl}=G,D={},A=[];S.user=true;S.hand=1;G.reset();S.hold=true;while(S.pz-gl.z>7)G.step(1/60);let n=0,post=0,runs=0;const o=G;const tick=()=>{if(S.phase=='skate'){const u=S.t*4;S.tx=Math.sin(u)*.55;if(S.pz-gl.z<6)G.shoot(.6)}else if(++post>25){post=0;runs++;if(runs>12)return R(Object.keys(D).map(k=>{const a=D[k].sort((x,y)=>x-y);return k+' med '+a[a.length>>1].toFixed(1)+' p95 '+a[a.length*.95|0].toFixed(1)+' max '+a[a.length-1].toFixed(0)}).join(' | '));G.reset();S.hold=true;while(S.pz-gl.z>7)G.step(1/60)}
      const k=S.phase=='skate'?'skate':post<25?'shot':'stop',t=performance.now();G.frame(1/60);(D[k]??=[]).push(performance.now()-t);requestAnimationFrame(tick)};tick()})""")
    pr=cd.send('Profiler.stop')['profile'];nn={x['id']:x for x in pr['nodes']};c=collections.Counter()
    for i,d in zip(pr['samples'],pr['timeDeltas']):
      cf=nn[i]['callFrame'];nm=(cf['functionName'] or 'anon')+('' if 'three' in cf['url'] else ':'+str(cf['lineNumber']+1))
      if nm not in('(idle)','(program)','(root)'):c[nm]+=d
    print(f,r);print('   ',[(k,round(v/1000)) for k,v in c.most_common(34)]);pg.close()
  b.close()
