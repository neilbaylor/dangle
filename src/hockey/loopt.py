# the real page in its own loop: what the browser does around the game's own script during play (style, layout, paint, compositing): loopt.py FILE
import sys,json,re
from playwright.sync_api import sync_playwright
f=sys.argv[1];s=open(f).read();s=s.replace('  if (/#still/.test(location.hash)) {','  window.GG={S,gl,shoot,R};\n  if (/#still/.test(location.hash)) {');open('dbgl.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgl.html',wait_until='domcontentloaded')
  pg.evaluate("()=>{const g=GG.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}");pg.wait_for_timeout(1500)
  def rush():
    pg.mouse.move(180,480);pg.mouse.down()
    for i in range(10):pg.mouse.move(180+(-1)**i*60,470,steps=3);pg.wait_for_timeout(60)
    pg.evaluate("()=>new Promise(r=>{const w=()=>GG.S.pz<8||GG.S.phase!='skate'?r():setTimeout(w,10);w()})");pg.evaluate("performance.mark('SHOT');GG.shoot(.8)");pg.mouse.up();pg.wait_for_timeout(3200)
  rush();rush()
  b.start_tracing(page=pg,path='/tmp/m2/tl.json',categories=['v8','devtools.timeline','blink.user_timing','disabled-by-default-devtools.timeline']);
  for i in range(4):rush()
  b.stop_tracing();b.close()
E=json.load(open('/tmp/m2/tl.json'))['traceEvents']
mt=[e['tid'] for e in E if e['name']=='FireAnimationFrame'];main=max(set(mt),key=mt.count)
FA=sorted([e for e in E if e['name']=='FireAnimationFrame' and e['tid']==main],key=lambda e:e['ts']);n=len(FA);dur=(FA[-1]['ts']-FA[0]['ts'])/1e6
T={}
for e in E:
  if e.get('ph')=='X' and e['tid']==main:
    t=T.setdefault(e['name'],[0,0,0]);t[0]+=e.get('dur',0)/1e3;t[1]+=1;t[2]=max(t[2],e.get('dur',0)/1e3)
print(f,'frames',n,'in',round(dur,1),'s')
for k in ['FireAnimationFrame','UpdateLayoutTree','Layout','PrePaint','Paint','Layerize','Commit','ParseHTML','MinorGC','MajorGC','HitTest','EventDispatch','UpdateLayerTree','Animation']:
  if k in T:print(k.ljust(20),f'total {T[k][0]:.1f} ms, {T[k][1]} times, worst {T[k][2]:.2f}')
S=[e['ts'] for e in E if e['name']=='SHOT'];big=sorted([e for e in E if e.get('ph')=='X' and e['tid']==main and e['name']in('RunTask','ThreadControllerImpl::RunTask')],key=lambda e:-e.get('dur',0))[:8]
fr=sorted([(e.get('dur',0)/1e3,e['ts']) for e in FA],reverse=True)[:8]
print('slowest frames:',[(round(d,1),'after shot '+str(round(min([(t-s)/1e6 for s in S if s<=t] or [-1]),2))) for d,t in fr])
import os;os.remove('dbgl.html')
