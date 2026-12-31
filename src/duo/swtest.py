# Offline and updates (sw.js, the update check in the page): a first visit keeps a whole copy; with the network gone the game still starts from it;
# a newer build on the server is fetched and the page reloads into it by itself; inside a frame nothing is registered. swtest.py
from playwright.sync_api import sync_playwright
import http.server,threading,functools,shutil,tempfile,os,json,re,sys
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
  def end_headers(s): s.send_header('Cache-Control','no-cache');super().end_headers()
T=tempfile.mkdtemp(prefix='swt');D=T+'/site';shutil.copytree('/home/claude/duo/out',D)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://localhost:{srv.server_port}/';bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('ok  ' if c else 'FAIL',n,x)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);pg=c.new_page();pg.set_default_timeout(120000);E=[]
  pg.on('pageerror',lambda e:E.append(str(e)[:300]))
  pg.goto(U);pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP")
  b0=pg.evaluate("DANGLEBUILD");ok('first visit starts',pg.evaluate("DANGLE.at()")=='title',b0);ok('first visit: nothing to wait for',pg.evaluate("DANGLEFRESH")=='first')
  pg.wait_for_function("navigator.serviceWorker.controller")
  n=pg.evaluate("(async()=>{const k=await caches.keys();return [k,(await (await caches.open(k[0])).keys()).length]})()")
  files=sum(len(f) for _,_,f in os.walk(D))-6 # (all but sw.js, version.json, the slow-device trial's lite.js and the three only the web asks for: share picture, robots, sitemap)
  ok('whole copy kept',n[0]==['dangle-'+b0] and n[1]==files,(n,files))
  # second visit, online, same build
  pg.reload();pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");ok('second visit: same build, straight on',pg.evaluate("DANGLEFRESH")=='same')
  # no network
  c.set_offline(True);pg.reload();pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP")
  ok('starts with no network',pg.evaluate("DANGLE.at()")=='title' and pg.evaluate("DANGLEFRESH")=='offline',pg.evaluate("DANGLEFRESH"))
  pg.touchscreen.tap(195,640);pg.wait_for_timeout(1500);ok('plays with no network',pg.evaluate("DANGLE.at()")=='play',pg.evaluate("DANGLE.at()"))
  # the other rink's music is fetched late: it must come from the kept copy too
  ok('late files come from the copy',pg.evaluate("fetch('music/vintage/home1.js').then(r=>r.ok,()=>false)"))
  c.set_offline(False)
  # a newer build appears on the server
  b1='feedfacecafe'
  for f in('index.html','sw.js','version.json'):
    s=open(D+'/'+f).read();open(D+'/'+f,'w').write(s.replace(b0,b1))
  s=open(D+'/shell.js').read();open(D+'/shell.js','w').write(s+'\nwindow.NEWSHELL=1;')
  pg.reload();pg.wait_for_function("window.DANGLEBUILD=='%s'&&window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP"%b1)
  ok('newer build taken by itself',pg.evaluate("window.NEWSHELL")==1 and pg.evaluate("DANGLE.at()")=='title')
  k=pg.evaluate("caches.keys()");ok('old copy thrown away',k==['dangle-'+b1],k)
  pg.reload();pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");ok('and then it is just the current one',pg.evaluate("DANGLEFRESH")=='same',pg.evaluate("DANGLEFRESH"))
  # a broken newer build (a file missing) is not taken
  b2='deadbeef0000'
  for f in('index.html','sw.js','version.json'):
    s=open(D+'/'+f).read();open(D+'/'+f,'w').write(s.replace(b1,b2))
  os.rename(D+'/counter.js',D+'/counter.gone')
  pg.reload();pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP")
  ok('a broken build is left alone',pg.evaluate("DANGLEBUILD")==b1 and pg.evaluate("DANGLE.at()")=='title',pg.evaluate("[DANGLEBUILD,DANGLEFRESH]"))
  os.rename(D+'/counter.gone',D+'/counter.js')
  # a build fetched earlier and left waiting is passed over when a still newer one is out: one step to the newest, not two
  cur=b2
  def ship(new):
    global cur
    for f in('index.html','sw.js','version.json'):
      s=open(D+'/'+f).read();open(D+'/'+f,'w').write(s.replace(cur,new))
    cur=new
  pg.evaluate("sessionStorage.clear()");ship('aaaa11110000');pg.evaluate("(async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update().catch(()=>0);for(let i=0;i<200&&!r.waiting;i++)await new Promise(q=>setTimeout(q,100));return !!r.waiting})()")
  w=pg.evaluate("(async()=>!!(await navigator.serviceWorker.getRegistration()).waiting)()");ship('bbbb22220000');SEEN=[]
  pg.on('framenavigated',lambda f:SEEN.append(1));pg.reload();pg.wait_for_function("window.DANGLEBUILD=='bbbb22220000'&&window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP")
  ok('an older waiting build is passed over',w and len(SEEN)==2,(w,len(SEEN)));k=pg.evaluate("caches.keys()");ok('only the newest is kept',k==['dangle-bbbb22220000'],k)
  # back after a while, never closed: it notices by itself
  ship('cccc33330000');pg.evaluate("()=>{window.DANGLEAWAY=1;let v='hidden';Object.defineProperty(document,'visibilityState',{get:()=>v,configurable:true});document.dispatchEvent(new Event('visibilitychange'));setTimeout(()=>{v='visible';document.dispatchEvent(new Event('visibilitychange'))},300)}")
  pg.wait_for_function("window.DANGLEBUILD=='cccc33330000'&&window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");ok('back after a while: the newest by itself',True)
  # inside a frame (as in the Claude app): nothing registered
  pg2=c.new_page();pg2.set_default_timeout(120000);pg.close();pg2.set_content(f'<iframe src="{U.replace("localhost","127.0.0.1")}" style="width:390px;height:700px"></iframe>');fr=pg2.frames[1]
  fr.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");ok('in a frame: off',fr.evaluate("DANGLEFRESH")=='off' and fr.evaluate("navigator.serviceWorker?navigator.serviceWorker.getRegistrations().then(r=>r.length):0")==0)
  ok('no page errors',not E,E[:3]);b.close()
print('bad',bad);shutil.rmtree(T,ignore_errors=True)
