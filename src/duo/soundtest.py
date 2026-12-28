# Sound, checked in the two-look page: python3 soundtest.py [quick | 1 | 2 | 3 | x]   (1, 2, 3: that set's link alone; x: joined links, the page-made fallback and a supplied file; nothing: all of it, about ten minutes)
#  without a sound word: sound.js is never asked for, no AudioContext is made, no source ever starts
#  with #sound-1..3 (alone and joined to another word): the file comes, buffers are made behind the loader (how long, how many MB, worker or page),
#  the first tap lets sound start, and through played rushes every call from the game is logged against the game's own events (the call letters, the screens)
from playwright.sync_api import sync_playwright
import http.server,threading,functools,sys,json,time
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/duo/out'));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/';bad=0;QUICK='quick' in sys.argv
def ok(n,c,x=''):
  global bad;bad+=not c;print('ok  ' if c else 'FAIL',n,x)
INIT="""window.SNDLOG=[];window.AC=0;window.SRC=[];window.EV=[];
for(const k of ['AudioContext','webkitAudioContext']){const A=window[k];if(!A)continue;window[k]=function(...a){window.AC++;return new A(...a)};window[k].prototype=A.prototype}
{const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(w,o){const B=window.DANGLESND?.mixer?.B||{};let n='?';for(const k in B)if(B[k]===this.buffer)n=k;
  window.SRC.push([performance.now(),n,+((w||0)-this.context.currentTime).toFixed(3),o||0,this.loop,this.context.state]);return st.call(this,w,o)}}
addEventListener('DOMContentLoaded',()=>{new MutationObserver(m=>{for(const r of m){const t=r.target;
  if(t.id=='call'&&r.type=='childList'&&t.firstChild?.getAttribute)window.EV.push([performance.now(),'call',t.firstChild.getAttribute('aria-label'),t.lastChild.textContent]);
  if(r.type=='attributes'&&t.classList?.contains('look'))window.EV.push([performance.now(),'screen',t.className.replace('look','').trim(),t.dataset.era]);
  if(r.type=='attributes'&&t.id=='score'&&r.attributeName=='aria-label')window.EV.push([performance.now(),'score',t.getAttribute('aria-label')])}}).observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['class','aria-label']})})"""
def page(b,hash='',init=INIT,files=None):
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);pg=c.new_page();pg.set_default_timeout(180000);pg.E=[];pg.R=[]
  pg.add_init_script(init)
  if files: pg.add_init_script('window.DANGLESNDFILES='+json.dumps(files))
  pg.on('pageerror',lambda e:pg.E.append(str(e)[:400]));pg.on('console',lambda m:pg.E.append(m.text[:200]) if m.type=='error' else 0);pg.on('request',lambda r:pg.R.append(r.url.split('/')[-1]))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(U+hash);pg.wait_for_function("DANGLE.now&&DANGLE.now()");return pg
at=lambda pg:pg.evaluate("DANGLE.at()")
def rush(pg,keys=('ArrowLeft','ArrowRight'),hold=9,shoot=True):
  # one rush by keyboard: start (or next), stickhandle side to side, shoot, wait for the between-shots screen
  pg.keyboard.press('ArrowUp');pg.wait_for_function("DANGLE.at()=='play'");t=time.time()
  while pg.evaluate("DANGLE.eye()[8]")>hold and time.time()-t<30: # (hold: how far from the goal line the puck is when he shoots, m)
    for k in keys: pg.keyboard.down(k);pg.wait_for_timeout(200);pg.keyboard.up(k)
  if shoot: pg.keyboard.press(' ')
  pg.wait_for_function("DANGLE.at()=='wait'",timeout=120000)
def main():
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=user-gesture-required'])
  # ---- silent by default
  pg=page(b);pg.wait_for_function("DANGLE.two()==2");t0=pg.evaluate("DANGLE.at1")
  pg.tap('.look[data-on] #hR');rush(pg);pg.wait_for_timeout(300)
  ok('no word: sound.js never asked for','sound.js' not in pg.R,[r for r in pg.R if 'sound' in r]);ok('no word: no rink sound source starts',pg.evaluate("SRC.length")==0,pg.evaluate("SRC.length"));print('     (AudioContexts made without the word in this copy, which has no music.js:',pg.evaluate("AC"),')')
  ok('no word: no DANGLESND, no errors',pg.evaluate("typeof DANGLESND")=='undefined' and not pg.E,pg.E[:3]);print('     opening screen up at',t0,'ms without sound');pg.context.close()
  A=sys.argv[1] if len(sys.argv)>1 else ''
  for h in (['#sound-1'] if QUICK else ['#sound-'+A] if A in('1','2','3') else ['#prof-sound-2','#sound-3-soundpage'] if A=='x' else ['#sound-1','#sound-2','#sound-3','#prof-sound-2','#sound-3-soundpage']):
    pg=page(b,h);pg.wait_for_function("DANGLE.two()==2");I=pg.evaluate("({set:DANGLESND.set,ms:DANGLESND.ms,mb:DANGLESND.bytes/1e6,how:DANGLESND.how,n:Object.keys(DANGLESND.mixer.B).length,at1:DANGLE.at1,st:(()=>{const s=DANGLESND.state();delete s.kit;return s})()})")
    print(f"--- {h}: set {I['set']}, {I['n']} buffers, {I['mb']:.2f} MB, made in {I['ms']} ms by the {I['how']}, opening screen up at {I['at1']} ms")
    ok(h+': sound.js fetched once',pg.R.count('sound.js')==(2 if I['how']=='worker' else 1),pg.R.count('sound.js'));ok(h+': one AudioContext',pg.evaluate("AC")==1)
    ok(h+': silent before a tap',not I['st']['running'] and pg.evaluate("SRC.filter(s=>s[5]=='running').length")==0,I['st'])
    if 'prof' in h: ok(h+': prof still loads','prof.js' in pg.R)
    # first tap on a switch: sound starts, and at home that means the theme
    pg.tap('.look[data-on] #hR');pg.wait_for_timeout(700);s=pg.evaluate("(()=>{const s=DANGLESND.state();s.kit=s.kit&&s.kit.goal;return s})()");ok(h+': a tap lets sound start',s['running'] and s['state']=='running',s);ok(h+': crowd murmur loops at home',s['crowd'].startswith('amb'),s);ok(h+': its context is left at DANGLE.audio for the music to share',pg.evaluate('DANGLE.audio===DANGLESND.ctx&&!DANGLESND.shared'))
    pg.evaluate("SRC.length=0");pg.tap('.look[data-on] #hL');pg.wait_for_timeout(300);ok(h+': a switch makes no sound of ours',pg.evaluate("SRC.filter(s=>!s[4]).length")==0)
    n=1 if QUICK else 5 if h=='#sound-1' else 3 if h in('#sound-2','#sound-3') else 1;kinds=set();yells=0
    for i in range(n):
      pg.evaluate("SNDLOG.length=0;SRC.length=0;EV.length=0");rush(pg,hold=[9,6,12,7.5][i%4]);pg.wait_for_timeout(500)
      L=pg.evaluate("SNDLOG");S=pg.evaluate("SRC");E=pg.evaluate("EV");names=[l[2] for l in L];kinds|=set(names)
      call=[e for e in E if e[1]=='call'];res=[l for l in L if l[2] in('glove','blocker','pad','chest','poke','wide','around','post','bar','postin','barin','side','high','bottle','top','dangle','snipe','wrong','clean')]
      go=[l for l in L if l[2]=='go'];scr=[e for e in E if e[1]=='screen' and e[2]=='play'];sh=[l for l in L if l[2] in('shot','back')];sc=[e for e in E if e[1]=='score']
      d1=abs(res[0][0]-call[0][0]) if res and call else 999;d2=abs(sh[0][0]-sc[0][0]) if sh and sc else 999
      ok(f'{h} rush {i}: result sound with the call letters',d1<25,f"{res[0][2] if res else None} / {call[0][2:] if call else None} {d1:.1f} ms apart")
      ok(f'{h} rush {i}: shot sound with the shot',d2<25,f'{d2:.1f} ms apart')
      ok(f'{h} rush {i}: pickup, taps, strides, stop','pick' in names and names.count('tap')>=3 and names.count('stride')>=2 and ('stop' in names or 'poke' in names),{k:names.count(k) for k in set(names)})
      pk=[s for s in S if s[1].startswith('tap') and s[2]>0.5];st=[l for l in L if l[2]=='pick']
      ok(f'{h} rush {i}: blade meets puck when the skate-up ends',len(pk)==1 and st and abs(pk[0][2]-st[0][3])<0.02,(pk,st))
      yl=[l for l in L if l[2]=='yell'];yells+=len(yl);ok(f'{h} rush {i}: a yell, if any, comes before the blue line and nothing else of ours on a goal',all(l[4]>21 for l in yl) and not any(s[1] not in('?',) and s[1][:4] in('goal','bell','whis','blip') for s in S),[l[3:] for l in yl])
      mx=pg.evaluate("DANGLESND.state().voices");ok(f'{h} rush {i}: at most 8 voices',mx<=8,mx)
    print('     calls seen:',sorted(kinds),'| yells in',n,'rushes:',yells)
    if n>=5: ok(h+': one or two yells in five rushes',1<=yells<=3,yells)
    # between shots -> the other look: only the one on show sounds, its crowd takes over
    era=pg.evaluate("DANGLE.now()");pg.evaluate("SNDLOG.length=0;SRC.length=0");pg.tap('.look[data-on] #'+('eV' if era=='modern' else 'eM'));pg.wait_for_function(f"DANGLE.now()!='{era}'&&!document.getElementById('ring')");pg.wait_for_timeout(900)
    L=pg.evaluate("SNDLOG");s=pg.evaluate("(()=>{const s=DANGLESND.state();s.kit=s.kit&&s.kit.goal;return s})()");ok(h+': after the switch only the rink on show calls',all(l[1]!=era for l in L if l[2]!='tog') and s['live']!=era,(s,[l[1:3] for l in L][:6]))
    pg.keyboard.press(' ');pg.wait_for_function("DANGLE.at()=='wait'",timeout=120000);pg.wait_for_timeout(300)
    # home by the corner logo: theme back; hidden page: suspended
    pg.evaluate("SRC.length=0");pg.tap('.look[data-on] #home');pg.wait_for_timeout(500);ok(h+': the corner logo makes no sound of ours',pg.evaluate("SRC.filter(s=>!s[4]).length")==0)
    pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");pg.wait_for_timeout(300);ok(h+': hidden page: sound suspended',pg.evaluate("DANGLESND.ctx.state")=='suspended')
    pg.evaluate("Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");pg.wait_for_timeout(300);ok(h+': back in view: running',pg.evaluate("DANGLESND.ctx.state")=='running')
    ok(h+': no errors',not pg.E,pg.E[:4]);pg.context.close()
  # ---- the music player has made an AudioContext first (DANGLE.audio): sound uses that one and makes none of its own
  if A in('','x') and not QUICK:
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);pg=c.new_page();pg.set_default_timeout(180000);E=[]
    pg.add_init_script(INIT);pg.add_init_script("let d;Object.defineProperty(window,'DANGLE',{configurable:true,get:()=>d,set:v=>{d=v;v.audio=new AudioContext();window.MUSICCTX=v.audio}})")
    pg.on('pageerror',lambda e:E.append(str(e)[:300]))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto(U+'#sound-1');pg.wait_for_function("DANGLE.now&&DANGLE.now()")
    ok('shared: one AudioContext on the page, the one that was there',pg.evaluate("AC")==1 and pg.evaluate("DANGLESND.ctx===MUSICCTX&&DANGLESND.shared"),pg.evaluate("AC"))
    pg.tap('.look[data-on] #hR');pg.wait_for_timeout(600);ok('shared: plays on it',pg.evaluate("SRC.filter(s=>s[1].startsWith('amb')).length")>=1 and not E,E[:3]);c.close()
  b.close()
 print('bad',bad)
if __name__=='__main__': main()
