from playwright.sync_api import sync_playwright
import http.server,threading,functools,sys
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/duo/out'));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/';bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('ok  ' if c else 'FAIL',n,x)
def page(b,vw=390,vh=760,dpr=1,init=None):
  c=b.new_context(viewport={'width':vw,'height':vh},has_touch=True,is_mobile=True,device_scale_factor=dpr);pg=c.new_page();pg.set_default_timeout(120000);pg.E=[]
  if init: pg.add_init_script(init)
  pg.on('pageerror',lambda e:pg.E.append(str(e)[:400]));pg.on('console',lambda m:pg.E.append(m.text[:200]) if m.type=='error' else 0)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(U);pg.wait_for_function("DANGLE.now&&DANGLE.now()");return pg
at=lambda pg:pg.evaluate("DANGLE.at()");era=lambda pg:pg.evaluate("DANGLE.now()")
two=lambda pg:pg.wait_for_function("DANGLE.two()==2")
tap=lambda pg,i:pg.tap('.look[data-on]:not([style*=\"z-index: 1\"]) '+i)
def to(pg,e): pg.wait_for_function(f"DANGLE.now()=='{e}'&&!document.getElementById('ring')&&document.querySelectorAll('.look[data-on]').length==1&&!document.getElementById('cover').classList.contains('on')")
q=lambda pg,i,x:pg.evaluate(f"(()=>{{const e=document.querySelector('.look[data-era='+DANGLE.now()+'] {i}');return {x}}})()")
def main():
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b);ok('starts modern',era(pg)=='modern' and at(pg)=='title',at(pg));two(pg);ok('other rink ready behind',True);pg.wait_for_timeout(400);pg.screenshot(path='/tmp/m2/u0.png')
  tap(pg,'#hR');pg.wait_for_timeout(300)
  # how long from tap to the new rink on screen
  pg.evaluate("window.T={};new MutationObserver(()=>{if(document.getElementById('ring')&&!T.b)T.b=performance.now()}).observe(document.getElementById('page'),{childList:true});document.addEventListener('click',()=>{T.a=performance.now();T.b=0},true)")
  tap(pg,'#eV');to(pg,'vintage');ok('switches to vintage',at(pg)=='title');print('     tap to new rink showing:',round(pg.evaluate("T.b-T.a")),'ms')
  ok('keeps right hand',q(pg,'#hR',"e.getAttribute('aria-pressed')")=='true');pg.wait_for_timeout(300);pg.screenshot(path='/tmp/m2/u2.png')
  pg.touchscreen.tap(195,560);pg.wait_for_timeout(1200);ok('plays',at(pg)=='play',at(pg));ok('switch hidden in play',q(pg,'#era',"getComputedStyle(e).visibility")=='hidden');pg.screenshot(path='/tmp/m2/u3.png')
  tap(pg,'#home');pg.wait_for_timeout(500);ok('back to title',at(pg)=='title')
  for i in range(3): tap(pg,'#eM');to(pg,'modern');tap(pg,'#eV');to(pg,'vintage')
  ok('back and forth three times',era(pg)=='vintage')
  # between shots
  pg.touchscreen.tap(195,560);pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(5200);pg.keyboard.press(' ');pg.wait_for_function("DANGLE.at()=='wait'");s0=q(pg,'#score',"e.getAttribute('aria-label')");y0=q(pg,'#tally','e.innerHTML');pg.wait_for_timeout(300)
  tap(pg,'#eM');to(pg,'modern');ok('between shots: straight into a rush',at(pg)=='play',at(pg));ok('score comes along',q(pg,'#score',"e.getAttribute('aria-label')")==s0 and q(pg,'#tally','e.innerHTML')==y0,s0);pg.screenshot(path='/tmp/m2/u4.png')
  pg.wait_for_function("DANGLE.at()=='wait'",timeout=120000);pg.wait_for_timeout(300);tap(pg,'#hL');pg.wait_for_timeout(400);ok('hand between shots: straight into a rush',at(pg)=='play')
  ok('no errors',not pg.E,pg.E[:4])
  pg.goto('about:blank');pg.goto(U);pg.wait_for_function("DANGLE.now&&DANGLE.now()");ok('remembers modern',era(pg)=='modern')
  # flipping before the other one is ready
  pg.wait_for_timeout(1300);tap(pg,'#eV');to(pg,'vintage');ok('flips even while still building',at(pg)=='title');pg.keyboard.down('ArrowLeft');pg.wait_for_timeout(150);pg.keyboard.up('ArrowLeft');pg.wait_for_timeout(500);ok('keyboard starts it',at(pg)=='play');ok('no errors 2',not pg.E,pg.E[:4])
  # a phone short of memory: one rink at a time
  pg=page(b,init="localStorage.setItem('dangle-two','2,'+Date.now())");pg.wait_for_timeout(1500);ok('one at a time',pg.evaluate("document.querySelectorAll('.look').length")==1);e=era(pg);o='modern' if e=='vintage' else 'vintage'
  tap(pg,'#eM' if o=='modern' else '#eV');to(pg,o);ok('still flips',at(pg)=='title' and pg.evaluate("document.querySelectorAll('.look').length")==1);ok('no errors 3',not pg.E,pg.E[:4]);b.close()
 print('bad',bad)
if __name__=='__main__': main()
