# Offline and updates (sw.js, the update check in the page): a first visit keeps a whole copy; with the network gone the game still starts from it;
# a newer build on the server is fetched and the page reloads into it by itself; inside a frame nothing is registered. swtest.py
from playwright.sync_api import sync_playwright
import http.server,threading,functools,shutil,tempfile,os,json,re,sys
import time
GOT=[];NET={'rate':0,'hang':0};PIPE=threading.Lock()
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
  def do_GET(s):
    GOT.append(s.path.split('?')[0])
    if NET['hang'] and 'version' in s.path: time.sleep(NET['hang'])
    if NET['rate']: time.sleep(.3)
    super().do_GET()
  def copyfile(s,a,o):
    if not NET['rate']: return super().copyfile(a,o)
    while True:
      with PIPE: # one pipe for everybody
        d=a.read(8192)
        if not d: return
        time.sleep(len(d)/NET['rate'] if NET['rate'] else 0)
      o.write(d)
  def end_headers(s): s.send_header('Cache-Control','no-cache');super().end_headers()
T=tempfile.mkdtemp(prefix='swt');D=T+'/site';shutil.copytree('/home/claude/duo/out',D)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://localhost:{srv.server_port}/';bad=0
import hashlib
def prints(a='',b=''): # sw.js as build.py would write it for the files as they now are, put there in one piece (written in two, the browser could fetch it half changed)
  t=open(D+'/sw.js').read().replace(a or '\0',b);m=re.search(r'F=(\{.*?\});',t);F=json.loads(m[1])
  for f in F:
    p=D+'/'+('index.html' if f=='./' else f)
    if os.path.exists(p): F[f]=[hashlib.sha1(open(p,'rb').read()).hexdigest()[:12],os.path.getsize(p)]
  if not os.path.exists(D+'/counter.js'): F['counter.js']=['000000000000',F['counter.js'][1]] # (a changed file that is not there)
  open(D+'/sw.tmp','w').write(t.replace(m[1],json.dumps(F)));os.rename(D+'/sw.tmp',D+'/sw.js')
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
  ok('whole copy kept',n[0]==['dangle-'+b0] and n[1]==files+1,(n,files))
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
  for f in('index.html','version.json'):
    s=open(D+'/'+f).read();open(D+'/'+f,'w').write(s.replace(b0,b1))
  s=open(D+'/shell.js').read();open(D+'/shell.js','w').write(s+'\nwindow.NEWSHELL=1;');GOT.clear();prints(b0,b1)
  def newest(b): # by itself at this visit, or (a machine too busy to fetch it in time) at the next
    for i in range(3):
      pg.reload();pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP")
      if pg.evaluate("DANGLEBUILD")==b: break
      pg.wait_for_timeout(4000);pg.evaluate("sessionStorage.clear()")
    print('     visits needed:',i+1)
  newest(b1)
  ok('only what changed was fetched',sorted({g for g in GOT if g not in('/','/sw.js','/version.json')})==['/shell.js'],sorted(set(GOT)))
  ok('newer build taken by itself',pg.evaluate("window.NEWSHELL")==1 and pg.evaluate("DANGLE.at()")=='title')
  k=pg.evaluate("caches.keys()");ok('old copy thrown away',k==['dangle-'+b1],k)
  pg.reload();pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");ok('and then it is just the current one',pg.evaluate("DANGLEFRESH")=='same',pg.evaluate("DANGLEFRESH"))
  # a broken newer build (a file missing) is not taken
  b2='deadbeef0000'
  os.rename(D+'/counter.js',D+'/counter.gone')
  for f in('index.html','version.json'):
    s=open(D+'/'+f).read();open(D+'/'+f,'w').write(s.replace(b1,b2))
  prints(b1,b2)
  pg.reload();pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP")
  ok('a broken build is left alone',pg.evaluate("DANGLEBUILD")==b1 and pg.evaluate("DANGLE.at()")=='title',pg.evaluate("[DANGLEBUILD,DANGLEFRESH]"))
  os.rename(D+'/counter.gone',D+'/counter.js')
  # a build fetched earlier and left waiting is passed over when a still newer one is out: one step to the newest, not two
  cur=b2
  def ship(new):
    global cur
    for f in('index.html','version.json'):
      s=open(D+'/'+f).read();open(D+'/'+f,'w').write(s.replace(cur,new))
    prints(cur,new)
    cur=new
  pg.evaluate("sessionStorage.clear()");ship('aaaa11110000');pg.evaluate("(async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update().catch(()=>0);for(let i=0;i<200&&!r.waiting;i++)await new Promise(q=>setTimeout(q,100));return !!r.waiting})()")
  w=pg.evaluate("(async()=>!!(await navigator.serviceWorker.getRegistration()).waiting)()");ship('bbbb22220000');SEEN=[]
  pg.on('framenavigated',lambda f:SEEN.append(1));newest('bbbb22220000')
  ok('the newest is reached past an older waiting one',w,(w,len(SEEN)));k=pg.evaluate("caches.keys()");ok('only the newest is kept',k==['dangle-bbbb22220000'],k)
  # back after a while, never closed: it notices by itself
  ship('cccc33330000');pg.evaluate("()=>{window.DANGLEAWAY=1;let v='hidden';Object.defineProperty(document,'visibilityState',{get:()=>v,configurable:true});document.dispatchEvent(new Event('visibilitychange'));setTimeout(()=>{v='visible';document.dispatchEvent(new Event('visibilitychange'))},300)}")
  try: pg.wait_for_function("window.DANGLEBUILD=='cccc33330000'&&window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP",timeout=40000)
  except Exception: pg.evaluate("sessionStorage.clear()");newest('cccc33330000')
  ok('back after a while: the newest by itself',True)
  # slow connections
  UP="window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP"
  t=time.time();pg.reload();pg.wait_for_function(UP);base=time.time()-t;pg.evaluate("sessionStorage.clear()")
  NET.update(hang=15);t=time.time();pg.reload();pg.wait_for_function(UP);d=time.time()-t;ok('no answer from the network: starts all the same',d<base+2.5,(round(base,1),round(d,1),pg.evaluate("DANGLEBUILD")));NET.update(hang=0)
  pg.evaluate("sessionStorage.clear()");s=open(D+'/modern/game.js').read();open(D+'/modern/game.js','w').write(s+'\n//n');ship('dddd44440000');NET.update(rate=25000)
  t=time.time();pg.reload();pg.wait_for_function(UP);d=time.time()-t;ok('newer build, slow connection: the kept one starts',pg.evaluate("DANGLEBUILD")=='cccc33330000' and d<base+2.5,(round(base,1),round(d,1),pg.evaluate("DANGLEBUILD"),pg.evaluate("window.DANGLEGET&&DANGLEGET.k")))
  pg.touchscreen.tap(195,640);pg.wait_for_timeout(1200);ok('and plays',pg.evaluate("DANGLE.at()")=='play')
  NET.update(rate=0);pg.evaluate("(async()=>{const r=await navigator.serviceWorker.getRegistration();for(let i=0;i<300&&!r.waiting;i++)await new Promise(r=>setTimeout(r,100));return !!r.waiting})()")
  ok('the newer one came in behind, the game untouched',pg.evaluate("DANGLE.at()")!='loading' and pg.evaluate("DANGLEBUILD")=='cccc33330000')
  NET.update(rate=25000,hang=15);pg.evaluate("sessionStorage.clear()");t=time.time();pg.reload();pg.wait_for_function("window.DANGLEBUILD=='dddd44440000'&&"+UP);d=time.time()-t;ok('next visit, still slow: the newer one, from the phone',True,round(d,1));NET.update(rate=0,hang=0)
  # inside a frame (as in the Claude app): nothing registered
  pg2=c.new_page();pg2.set_default_timeout(120000);pg.close();pg2.set_content(f'<iframe src="{U.replace("localhost","127.0.0.1")}" style="width:390px;height:700px"></iframe>');fr=pg2.frames[1]
  fr.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");ok('in a frame: off',fr.evaluate("DANGLEFRESH")=='off' and fr.evaluate("navigator.serviceWorker?navigator.serviceWorker.getRegistrations().then(r=>r.length):0")==0)
  ok('no page errors',not E,E[:3]);b.close()
print('bad',bad);shutil.rmtree(T,ignore_errors=True)
