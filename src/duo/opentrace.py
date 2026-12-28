# What the page's own thread does in the seconds after the opening screen appears (and around the first tap): opentrace.py [OUT_DIR] [#words]
#  A browser trace; every stretch of work over 3 ms is listed with what it was (script and where, style, layout, paint, picture decode, GC ...), with the 3D drawing swallowed.
import sys,json,functools,threading,http.server,collections
from playwright.sync_api import sync_playwright
O=([x for x in sys.argv[1:] if x[0]!='#']+['/home/claude/duo/out'])[0];W=''.join(x for x in sys.argv[1:] if x[0]=='#')
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=O));threading.Thread(target=srv.serve_forever,daemon=True).start()
NO="for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])WebGL2RenderingContext.prototype[f]=function(){};"
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=user-gesture-required'])
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(60000);pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script(NO)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  b.start_tracing(page=pg,categories=['devtools.timeline','v8','blink.user_timing','disabled-by-default-devtools.timeline'])
  pg.goto(f'http://127.0.0.1:{srv.server_port}/'+W);pg.wait_for_function("window.DANGLE&&DANGLE.at1",polling=50)
  pg.evaluate("performance.mark('OPEN')");pg.wait_for_timeout(3500);pg.evaluate("performance.mark('TAP')");pg.touchscreen.tap(195,560);pg.wait_for_timeout(2500);pg.evaluate("performance.mark('END')")
  T=json.loads(b.stop_tracing())['traceEvents'];b.close()
mk={e['name']:e['ts'] for e in T if e.get('cat')=='blink.user_timing' and e['name'] in('OPEN','TAP','END')}
tid=collections.Counter((e['pid'],e['tid']) for e in T if e['name'] in('FunctionCall','EvaluateScript','UpdateLayoutTree')).most_common(1)[0][0]
E=[e for e in T if (e['pid'],e['tid'])==tid and e.get('ph')=='X' and e['ts']>=mk['OPEN']-300000 and e['ts']<=mk['END']]
top=[e for e in E if e['name'] in('RunTask','ThreadControllerImpl::RunTask')] or E
def inside(t):
  kids=[e for e in E if e is not t and e['ts']>=t['ts'] and e['ts']+e.get('dur',0)<=t['ts']+t['dur'] and e['name'] not in('RunTask','ThreadControllerImpl::RunTask')]
  agg=collections.defaultdict(float)
  for k in kids:
    if k['name'] in('FunctionCall','EvaluateScript','EventDispatch','TimerFire','FireAnimationFrame','UpdateLayoutTree','Layout','Paint','PrePaint','Layerize','Commit','MinorGC','MajorGC','V8.GC_SCAVENGER','ParseHTML','Decode Image','RunMicrotasks','v8.compile','HitTest','ScheduleStyleRecalculation','IntersectionObserverController::computeIntersections'):
      d=k.get('args',{}).get('data',{});w=k['name']+(' '+str(d.get('url','')).split('/')[-1]+':'+str(d.get('lineNumber','')) if d.get('url') else '')+(' '+d.get('type','') if d.get('type') else '')
      agg[w]+=k['dur']/1000
  return sorted(agg.items(),key=lambda x:-x[1])[:5]
SKIP=('Commit','Layerize','PrePaint','Paint')  # (painting and handing over in the software browser say nothing about a phone)
def own(t):
  k=dict(inside(t));return sum(v for n,v in k.items() if n.split(' ')[0] in('FunctionCall','EvaluateScript','UpdateLayoutTree','Layout','MajorGC','MinorGC','V8.GC_SCAVENGER','TimerFire','EventDispatch') and not n.startswith('FunctionCall game.js'))
for name,a,z in(('the 0.3 s before the opening screen appears',mk['OPEN']-300000,mk['OPEN']),('the 3.5 s after it appears',mk['OPEN'],mk['TAP']),('the first tap and 2.5 s of the rush',mk['TAP'],mk['END'])):
  L=[e for e in top if a<=e['ts']<z];tot=collections.defaultdict(lambda:[0,0.,0.])
  for e in L:
    for n,v in inside(e):
      if n.split(' ')[0] in SKIP or n.startswith('FireAnimationFrame'):continue
      n=n.replace('FunctionCall game.js:8','the game\'s frame');t=tot[n];t[0]+=1;t[1]+=v;t[2]=max(t[2],v)
  print('=====',name);print('   work on the page thread by kind (times, total ms, longest ms):')
  for n,t in sorted(tot.items(),key=lambda x:-x[1][1])[:14]:print('     %-52s %4d  %7.1f  %6.1f'%(n[:52],t[0],t[1],t[2]))
  big=[e for e in L if own(e)>5];print('   stretches with over 5 ms of work besides the game frame and painting:',len(big))
  for e in big:print('     at %+6.0f ms  %5.1f ms  '%((e['ts']-(mk['TAP'] if a>=mk['TAP'] else mk['OPEN']))/1000,own(e)),'  '.join(f'{k} {v:.1f}' for k,v in inside(e) if k.split(' ')[0] not in SKIP)[:150])
