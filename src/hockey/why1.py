# what the engine is doing inside the slow frames of a fresh page (collection, compiling, throwing compiled code away): why1.py FILE
import sys,json
from playwright.sync_api import sync_playwright
src=open('first.py').read();J=src.split('J="""')[1].split('"""')[0].replace("G.frame(1/60);D.push","performance.mark('F'+n);G.frame(1/60);performance.mark('E');D.push")
f=sys.argv[1];kind=sys.argv[2] if len(sys.argv)>2 else 'goal'
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760})
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded')
  pg.evaluate("()=>{if(G.rehearsal)for(const _ of G.rehearsal());G.frame(1e-5);const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}");pg.wait_for_timeout(700)
  b.start_tracing(page=pg,path='/tmp/m2/tr.json',categories=['v8','v8.compile','devtools.timeline','blink.user_timing','disabled-by-default-v8.gc','disabled-by-default-v8.compile','disabled-by-default-v8.turbofan'])
  print(pg.evaluate(J,[kind]));b.stop_tracing();b.close()
E=json.load(open('/tmp/m2/tr.json'))['traceEvents']
M=sorted([(e['ts'],e['name']) for e in E if 'user_timing' in e.get('cat','') and e['name'][0] in 'FE' and e.get('ph') in('R','I','i','n')]);F=[]
for i,(t,n) in enumerate(M):
  if n[0]=='F' and i+1<len(M):F.append((M[i+1][0]-t,t,M[i+1][0],n))
F.sort(reverse=True);main=[e['tid'] for e in E if e['name']=='FunctionCall' or 'user_timing' in e.get('cat','')]
main=max(set(main),key=main.count)
for d,a,z,n in F[:7]:
  T={}
  for e in E:
    if e.get('ph')=='X' and e['tid']==main and a<=e['ts']<z:T[e['name']]=[T.get(e['name'],[0,0])[0]+e.get('dur',0)/1e3,T.get(e['name'],[0,0])[1]+1]
  print(n,round(d/1e3,1),'ms:',', '.join(f'{k} {v[0]:.1f}/{v[1]}' for k,v in sorted(T.items(),key=lambda x:-x[1][0])[:9]))
