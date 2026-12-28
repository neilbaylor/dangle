# first-use hitches without the machine's noise: fresh pages, each frame a task of its own, and the processor time that task really used (not the clock):
# fresh.py FILE [PAGES]   -> per frame after the shot: typical and worst processor time, the frames that stand out, and what was inside them
import sys,json,os,statistics as st
from playwright.sync_api import sync_playwright
f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 4
src=open('first.py').read();J=src.split('J="""')[1].split('"""')[0].replace("G.frame(1/60);D.push","performance.mark('F:'+n);G.frame(1/60);D.push").replace("G.shoot(.75,kind=='goal'?.84:0);","performance.mark('F:shoot');G.shoot(.75,kind=='goal'?.84:0);")
ALL={};IN={}
with sync_playwright() as p:
  for r in range(N):
    for kind in('goal','save'):
      b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
      pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+os.getcwd()+'/'+f+'#still',wait_until='domcontentloaded')
      pg.evaluate("()=>{if(G.rehearsal)for(const _ of G.rehearsal());G.frame(1e-5);const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}");pg.wait_for_timeout(700)
      TR='/tmp/m2/fr.json';b.start_tracing(page=pg,path=TR,categories=['v8','v8.compile','devtools.timeline','blink.user_timing','disabled-by-default-v8.gc','disabled-by-default-v8.compile','toplevel'])
      pg.evaluate(J,[kind]);b.stop_tracing();b.close()
      E=json.load(open(TR))['traceEvents'];M=sorted([(e['ts'],e['name'][2:],e['tid']) for e in E if e['name'].startswith('F:')])
      if not M:continue
      main=M[0][2];X=sorted([e for e in E if e.get('ph')=='X' and e['tid']==main and 'tdur' in e],key=lambda e:e['ts'])
      top=[e for e in X if e['name'] in('RunTask','ThreadControllerImpl::RunTask')]
      import bisect;ts=[e['ts'] for e in top]
      for t,n,_ in M:
        i=bisect.bisect_right(ts,t)-1
        if i<0 or top[i]['ts']+top[i]['dur']<t:continue
        e=top[i];k=(kind,n);ALL.setdefault(k,[]).append(e['tdur']/1e3)
        sub={}
        for x in X:
          if e['ts']<=x['ts']<e['ts']+e['dur'] and x['name'] in('UpdateLayoutTree','Layout','ParseHTML','MinorGC','MajorGC','V8.GC_SCAVENGER','v8.compile','V8.CompileCode','V8.DeoptimizeCode','V8.OptimizeCode','V8.FinalizeMaglevConcurrentCompilation','V8.MaglevConcurrentFinalize','V8.OptimizeConcurrentFinalize','V8.StackGuard','EvaluateScript','V8.BytecodeBudgetInterruptWithStackCheck','V8.MarkCandidatesForOptimization'):sub[x['name']]=sub.get(x['name'],0)+x['tdur']/1e3
        IN.setdefault(k,[]).append(sub)
for kind in('goal','save'):
  K=[k for k in ALL if k[0]==kind];sk=[st.median(ALL[k]) for k in K if k[1].startswith('skate')];af=[st.median(ALL[k]) for k in K if k[1].startswith('after')]
  print(f,kind,'processor ms a frame, typical: skating',round(st.median(sk),2),' after the shot',round(st.median(af),2),'  pages',N)
  base=st.median(af);W=sorted([(st.median(ALL[k]),max(ALL[k]),k[1]) for k in K if not k[1].startswith('title')],reverse=True)[:9]
  for m,mx,n in W:
    S={};[S.__setitem__(a,S.get(a,0)+v/len(IN[(kind,n)])) for d in IN[(kind,n)] for a,v in d.items()]
    print(f'   {n:9s} typical {m:5.2f} worst {mx:5.2f}  inside:',', '.join(f'{a} {v:.2f}' for a,v in sorted(S.items(),key=lambda z:-z[1])[:5] if v>.03))
  tot=sum(max(0,st.median(ALL[k])-base) for k in K if k[1].startswith('after') or k[1]=='shoot');print('   extra over typical, summed over the frames after the shot:',round(tot,1),'ms')
