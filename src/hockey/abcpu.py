# script cost a frame in processor time (what the work took, not the clock: a busy machine doesn't move it), builds in turn: abcpu.py OLD NEW [ROUNDS]
# drawing itself is switched off; phases: skating far, skating near, the shot, the stop
import sys,json,os,bisect,statistics as st
from playwright.sync_api import sync_playwright
fs=sys.argv[1:3];N=int(sys.argv[3]) if len(sys.argv)>3 else 14
J="""()=>{const {S,gl}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;const m=(k,n)=>{performance.mark('B:'+k+':'+n);for(let i=0;i<n;i++)G.frame(1/60);performance.mark('E:'+k)};
 return new Promise(async r=>{const z=()=>new Promise(q=>setTimeout(q,0));G.reset();S.hold=true;while(S.pz-gl.z>14)G.step(1/60);S.tx=.5;await z();m('far',20);await z();while(S.pz-gl.z>7.5)G.step(1/60);S.tx=-.4;await z();m('near',14);await z();G.shoot(.6);await z();m('shot',18);await z();m('stop',26);await z();r(0)})}"""
R={f:{} for f in fs}
with sync_playwright() as p:
  B={};P={}
  for f in fs:
    B[f]=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=B[f].new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+os.getcwd()+'/'+f+'#still',wait_until='domcontentloaded')
    pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}");P[f]=pg
    for i in range(6):pg.evaluate(J)
    B[f].start_tracing(page=pg,path='/tmp/m2/ab_'+str(fs.index(f))+'.json',categories=['blink.user_timing','toplevel'])
  for r in range(N):
    for f in (fs if r%2 else fs[::-1]):P[f].evaluate(J)
  for f in fs:
    B[f].stop_tracing();E=json.load(open('/tmp/m2/ab_'+str(fs.index(f))+'.json'))['traceEvents'];M=[e for e in E if e['name'].startswith('B:')]
    main=M[0]['tid'];top=sorted([e for e in E if e.get('ph')=='X' and e['tid']==main and 'tdur' in e and e['name'] in('RunTask','ThreadControllerImpl::RunTask')],key=lambda e:e['ts']);ts=[e['ts'] for e in top]
    for m in M:
      i=bisect.bisect_right(ts,m['ts'])-1;_,k,n=m['name'].split(':');R[f].setdefault(k,[]).append(top[i]['tdur']/1e3/int(n))
    B[f].close()
q=lambda v:sum(sorted(v)[:max(1,len(v)//4)])/max(1,len(v)//4)
for f in fs:print(f.ljust(12),'  '.join(f"{k} {q(v):.3f} ms (middle {st.median(v):.3f})" for k,v in R[f].items()),'  all, best quarter',round(sum(q(v) for v in R[f].values())/len(R[f]),3))
