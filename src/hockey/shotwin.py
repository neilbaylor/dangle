# what the browser does round each frame, by time since the shot: page work on the main thread (style, paint, layers, commit), letters being rastered
# on the worker threads, and the worst frames in each window: shotwin.py FILE [RUSHES] [DPR]   (drawing is switched off: this is the page, not the 3D)
import sys,json,os
from playwright.sync_api import sync_playwright
import bisect
def report(TR,f,N,dpr):
  E=json.load(open(TR))['traceEvents']
  names={(e['pid'],e['tid']):e['args']['name'] for e in E if e.get('name')=='thread_name'}
  mt=[(e['pid'],e['tid']) for e in E if e['name']=='FireAnimationFrame'];main=max(set(mt),key=mt.count)
  S=sorted(e['ts'] for e in E if e['name']=='SHOT')
  def since(t):
    a=[t-s for s in S if s<=t];return min(a)/1e6 if a else -1
  W=[(0,.3),(.3,.5),(.5,.7),(.7,1.0),(1.0,1.5),(1.5,2.0),(2.0,2.4),(2.4,3.0)]
  def win(t):
    d=since(t)
    for i,(a,z) in enumerate(W):
      if a<=d<z:return i
    return None
  FA=sorted([e for e in E if e['name']=='FireAnimationFrame' and (e['pid'],e['tid'])==main and e.get('ph')=='X'],key=lambda e:e['ts'])
  # frames: from one animation frame's start to the next; page work = everything on the main thread in between that is not the game's own script
  keys=['UpdateLayoutTree','Layout','PrePaint','Paint','Layerize','Commit','MinorGC','MajorGC']
  B=[{k:0 for k in keys+['script','frames','gap','late','raster','rasterN','worstpage','worstscript']} for _ in W]
  X=[e for e in E if e.get('ph')=='X']
  for i,e in enumerate(FA[:-1]):
    w=win(e['ts'])
    if w is None:continue
    o=B[w];o['frames']+=1;d=e.get('tdur',e['dur'])/1e3;o['script']+=d;o['worstscript']=max(o['worstscript'],d);g=(FA[i+1]['ts']-e['ts'])/1e3;o['gap']+=g;o['late']+=g>25
  PG=[{} for _ in FA]
  import bisect
  ts=[e['ts'] for e in FA]
  for e in X:
    k=(e['pid'],e['tid'])
    if k==main and e['name'] in keys:
      i=bisect.bisect_right(ts,e['ts'])-1
      if i<0:continue
      w=win(ts[i])
      if w is None:continue
      B[w][e['name']]+=e.get('tdur',e['dur'])/1e3;PG[i][e['name']]=PG[i].get(e['name'],0)+e.get('tdur',e['dur'])/1e3
    elif e['name'] in('RasterTask','ImageDecodeTask','TileManager::FlushAndIssueSignals') and e['name']=='RasterTask':
      w=win(e['ts'])
      if w is not None:B[w]['raster']+=e.get('tdur',e['dur'])/1e3;B[w]['rasterN']+=1
  for i,pgw in enumerate(PG):
    w=win(ts[i])
    if w is not None:B[w]['worstpage']=max(B[w]['worstpage'],sum(v for k,v in pgw.items() if 'GC' not in k))
  print(f,'rushes',N,'dpr',dpr,'   (processor ms a frame unless said: what the work really took, whatever else the machine was doing)')
  # the heaviest frame of each rush in the second after the shot: the game's script plus the page work that follows it
  H=[]
  for s0 in S:
    c=[(FA[i].get('tdur',FA[i]['dur'])/1e3+sum(v for k,v in PG[i].items() if 'GC' not in k),FA[i].get('tdur',FA[i]['dur'])/1e3,PG[i],(ts[i]-s0)/1e6) for i in range(len(FA)) if 0<=ts[i]-s0<1e6]
    if c:H.append(max(c,key=lambda z:z[0]))
  typ=sorted(FA[i].get('tdur',FA[i]['dur'])/1e3+sum(v for k,v in PG[i].items() if 'GC' not in k) for i in range(len(FA)))[len(FA)//2]
  print('typical frame, script + page work:',round(typ,2),'ms.  Heaviest frame in the second after each shot:')
  for tot,sc,pgw,at in H:print(f'   {tot:5.2f} ms at +{at:.2f} s: script {sc:.2f}, '+', '.join(f'{k} {v:.2f}' for k,v in sorted(pgw.items(),key=lambda z:-z[1]) if v>.02))
  print('   middle of those:',round(sorted(h[0] for h in H)[len(H)//2],2),'ms')
  print('after shot'.ljust(11),'frames script worstS  style layout prepaint paint layerize commit  page worstP |  GC ms(total) | raster ms(total)/tiles | gap  late')
  for (a,z),o in zip(W,B):
    n=max(1,o['frames']);pg_=sum(o[k] for k in keys[:6])
    print(f'{a:.1f}-{z:.1f} s'.ljust(11),f"{o['frames']:5d} {o['script']/n:6.2f} {o['worstscript']:6.1f}  {o['UpdateLayoutTree']/n:5.2f} {o['Layout']/n:6.2f} {o['PrePaint']/n:8.2f} {o['Paint']/n:5.2f} {o['Layerize']/n:8.2f} {o['Commit']/n:6.2f} {pg_/n:5.2f} {o['worstpage']:6.1f} | {o['MinorGC']+o['MajorGC']:6.1f}        | {o['raster']:7.1f} / {o['rasterN']:3d}          | {o['gap']/n:5.1f} {o['late']:3d}")
  # compositor and gpu threads in the half second the letters come in
  T={}
  for e in X:
    if e['name'] in('ThreadControllerImpl::RunTask','RunTask','ThreadPool_RunTask'):
      d=since(e['ts'])
      if .3<=d<1.0:
        k=names.get((e['pid'],e['tid']),'?');T[k]=T.get(k,0)+e.get('tdur',e['dur'])/1e3
  print('threads busy 0.3-1.0 s after the shot (ms a rush):','  '.join(f'{k} {v/N:.0f}' for k,v in sorted(T.items(),key=lambda x:-x[1])[:8]))
if __name__=='__main__':
  f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 5;dpr=float(sys.argv[3]) if len(sys.argv)>3 else 2
  s=open(f).read();s=s.replace('  if (/#still/.test(location.hash)) {','  window.GG={S,gl,shoot,R};\n  if (/#still/.test(location.hash)) {');open('dbgw.html','w').write(s)
  TR='/tmp/m2/sw.json'
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=dpr);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+os.getcwd()+'/dbgw.html',wait_until='domcontentloaded')
    pg.evaluate("()=>{const g=GG.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}");pg.wait_for_timeout(1500)
    def rush(i):
      pg.mouse.move(180,480);pg.mouse.down()
      for k in range(10):pg.mouse.move(180+(-1)**k*60,470,steps=3);pg.wait_for_timeout(60)
      pg.evaluate("()=>new Promise(r=>{const w=()=>GG.S.pz<8||GG.S.phase!='skate'?r():setTimeout(w,10);w()})")
      pg.evaluate("([g])=>{if(g){GG.gl.x=-.88;GG.gl.v=-1;GG.gl.set=0}performance.mark('SHOT');GG.shoot(.8,g?.84:0)}",[i%2]);pg.mouse.up();pg.wait_for_timeout(3000)
    b.start_tracing(page=pg,path=TR,categories=['v8','devtools.timeline','blink.user_timing','disabled-by-default-devtools.timeline','cc','gpu','toplevel'])
    for i in range(N):rush(i)
    b.stop_tracing();b.close()
  os.remove('dbgw.html')
  report(TR,f,N,dpr)
