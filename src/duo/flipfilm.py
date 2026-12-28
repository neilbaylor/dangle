# the switch between looks one frame at a time (clock turned by hand, see step.py): what is on screen each frame, and a sheet of every 3rd frame.
# flipfilm.py OUT_DIR NAME CASE [from era] [nofilm]    CASE: solowait (one at a time, from between shots), ready (other look built), early (tap right after the page appears), solo (phone that keeps one at a time), wait (early, from between shots)
import sys,subprocess,json,http.server,threading,functools
from playwright.sync_api import sync_playwright
from step import CLOCK
a=sys.argv[1:]+['']*5;O=a[0] or '/home/claude/duo/out';NAME=a[1] or 'flip';CASE=a[2] or 'ready';E=a[3] or 'modern';FILM=a[4]!='nofilm';TO='vintage' if E=='modern' else 'modern'
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=O));threading.Thread(target=srv.serve_forever,daemon=True).start()
LOG="""()=>{const L=[...document.querySelectorAll('.look')].map(r=>{const c=getComputedStyle(r),s=r.querySelector('.still'),g=r.querySelector('#go'),u=r.querySelector('#ui'),P=['#ui h1','#picks','#moves','#go'].map(q=>{const e=r.querySelector(q);return [e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight].join()}).join(' ');
 return {era:r.dataset.era[0],on:'on' in r.dataset,z:c.zIndex,hold:r.dataset.hold??'-',cls:r.className.replace('look','').trim(),clip:c.clipPath=='none'?'':Math.round(parseFloat(c.clipPath.slice(7))),still:s?+getComputedStyle(s).opacity:'-',loaded:s?s.complete&&s.naturalWidth>0:'-',
  go:g?(getComputedStyle(g,':after').content.replace(/"/g,'')!='none'&&'hold' in r.dataset?getComputedStyle(g,':after').content.replace(/"/g,''):g.textContent):'',ui:getComputedStyle(u).visibility=='hidden'?0:+getComputedStyle(u).opacity,lay:P,img:[...r.querySelectorAll('#era img')].every(i=>i.complete&&i.naturalWidth>0)}});
return {now:DANGLE.now()||'-',ring:!!document.getElementById('ring'),cover:document.getElementById('cover').classList.contains('on'),L}}"""
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('ok  ' if c else 'FAIL',n,x)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=1);pg=c.new_page();pg.set_default_timeout(170000);ER=[]
  pg.add_init_script(CLOCK+('' if CASE=='ready' else 'V.start();')+f"localStorage.setItem('dangle-era','{E}');"+("localStorage.setItem('dangle-two','2,'+Date.now())" if CASE.startswith('solo') else ''));pg.on('pageerror',lambda e:ER.append(str(e)[:300]))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(f'http://127.0.0.1:{srv.server_port}/')
  if CASE=='ready': pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&DANGLE.two()==2");pg.wait_for_timeout(500);pg.evaluate("V.start()")
  else:
    # the clock is ours from the start: turn it until the first look is up
    for i in range(600):
      if pg.evaluate("!!(window.DANGLE&&DANGLE.now&&DANGLE.now())"): break
      pg.wait_for_timeout(100);pg.evaluate("window.V&&V.step()")
  for i in range(4 if CASE.endswith('wait') else 22): pg.evaluate("V.step()")
  if CASE.endswith('wait'):
    pg.touchscreen.tap(195,640)
    for i in range(30): pg.evaluate("V.step()")
    pg.keyboard.press(' ')
    for i in range(400):
      pg.evaluate("V.step(1000/30)")
      if pg.evaluate("DANGLE.at()")=='wait': break
    for i in range(20): pg.evaluate("V.step()")
  L=[pg.evaluate(LOG)];fs=[];pg.tap(f".look[data-on] #e{TO[0].upper()}");done=None
  for i in range(1,150):
    pg.evaluate("V.step()");l=pg.evaluate(LOG);L.append(l)
    if FILM and i%3==1 and len(fs)<33:
      f=f'/tmp/m2/_{NAME}{i:03d}.png';pg.screenshot(path=f,timeout=120000);fs.append(f)
    if done is None and l['now']==TO and not l['ring'] and sum(x['on'] for x in l['L'])==1 and all(x['still'] in('-',0) or not x['on'] for x in l['L']): done=i
    if done is not None and i>=done+6: break
    if CASE!='ready' and l['now']!=TO and not l['ring'] and i>3: pg.wait_for_timeout(120) # the build is being rushed: give the real work time between our frames
  if fs: subprocess.run(['montage',*fs,'-tile','11x','-geometry','195x380+2+2','-background','#222',f'/tmp/m2/{NAME}.png']);[subprocess.run(['rm',f]) for f in fs]
  for i,l in enumerate(L):
    if i>3 and i%3 and i<len(L)-2: continue
    print(f"  {i:3d} {round(i*16.67):4d}ms now {l['now'][:1]} {'ring ' if l['ring'] else '     '}{'COVER ' if l['cover'] else ''}",' | '.join(f"{x['era']}{'*' if x['on'] else ' '} z{x['z']} {x['cls']:5s} hold:{x['hold'] or 'yes'} clip:{x['clip']} still:{x['still']} ui:{x['ui']} go:{x['go']}" for x in l['L']))
  new=lambda l:next((x for x in l['L'] if x['era']==TO[0]),None)
  shown=[i for i,l in enumerate(L) if new(l) and new(l)['on']]
  ok('the new look is on screen within 3 frames of the tap' if CASE=='ready' else 'the new look (its still and its screen) is on screen within 12 frames of the tap',bool(shown) and shown[0]<=(3 if CASE=='ready' else 12),f'frame {shown[0] if shown else None}')
  ok('no dark cover at any frame',not any(l['cover'] for l in L))
  ok('finishes',done is not None,f'frame {done}: {round((done or 0)*16.67)} ms on the hand-turned clock')
  vis=[new(L[i]) for i in shown];seen=[x for x in vis if x['ui']>0] or vis[:1]
  ok("the new look's screen is in one layout from its first frame to its last",len(set(x['lay'] for x in seen))==1,set(x['lay'] for x in seen))
  ok("its pictures are loaded when it first shows",vis[0]['img'] and vis[0]['loaded'] in('-',True))
  if CASE in('early','solo'): ok("while it is being built it says so, then 'Tap to start'",vis[0]['go'].startswith('Flooding') and vis[-1]['go']=='Tap to start',(vis[0]['go'],vis[-1]['go']))
  if CASE.endswith('wait'): ok('from between shots: none of the opening screen shows at any frame',all(x['ui']==0 or x['hold']=='away' or 'title' not in x['cls'] for x in vis))
  cl=[x['clip'] for x in vis if x['clip']!=''];ok('the circle only ever grows',all(b_>=a_ for a_,b_ in zip(cl,cl[1:])) and len(cl)>10,f'{len(cl)} frames, {cl[0] if cl else ""} px to {cl[-1] if cl else ""} px')
  ok('no errors',not ER,ER[:3]);print('bad',bad);b.close()
import os;os._exit(0)
