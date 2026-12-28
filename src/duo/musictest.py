# the organ and the arena track: what starts and stops when (musictest.py). The page's sound calls are logged; nothing is listened to.
import sys;sys.argv=sys.argv[:1];exec(open('/home/claude/duo/test.py').read().split('def main')[0])
INIT="""window.LOG=[];try{if(!/quiet|fresh/.test(location.hash))localStorage.setItem("dangle-sound","1")}catch{};(()=>{const A=window.AudioContext;window.AudioContext=function(o){const c=new A(o);c.suspend();return c}; // as on a phone: no sound until a touch
const st=AudioBufferSourceNode.prototype.start,sp=AudioBufferSourceNode.prototype.stop,rp=AudioParam.prototype.linearRampToValueAtTime;
AudioBufferSourceNode.prototype.start=function(w,o){LOG.push(['start',+this.buffer.duration.toFixed(2),this.loop?1:0,Math.round(performance.now()),DANGLE.at(),DANGLE.now()]);return st.apply(this,arguments)};
AudioBufferSourceNode.prototype.stop=function(w){LOG.push(['stop',+(w-this.context.currentTime).toFixed(2),0,Math.round(performance.now()),DANGLE.at()]);return sp.apply(this,arguments)};})()"""
log=lambda pg:pg.evaluate("LOG.splice(0)")
def main():
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=user-gesture-required'])
  # 1. first touch is the tap that starts the game
  pg=page(b,init=INIT);two(pg);pg.wait_for_timeout(6000);L=log(pg);ok('silent before any touch',not L,L)
  pg.touchscreen.tap(195,560);pg.wait_for_timeout(900);L=log(pg);print('    ',L)
  ok('first tap: theme starts over the skate to the puck',any(x[0]=='start' and x[2]==1 and x[1]>15 for x in L));ok('and is told to stop within 3 s',any(x[0]=='stop' and 2<x[1]<3 for x in L))
  pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(5200);pg.keyboard.press(' ');pg.wait_for_function("document.querySelector('.look[data-era='+DANGLE.now()+'] #call.on')",timeout=120000);pg.wait_for_timeout(300);L=log(pg);print('    ',L)
  goal=pg.evaluate("document.querySelector('.look[data-era='+DANGLE.now()+'] #call b').getAttribute('aria-label')");st=[x for x in L if x[0]=='start']
  ok('modern: a goal has its sting, and so has a save ('+goal+')',len(st)==1 and ((4<st[0][1]<5.2) if goal=='Goal!' else 2<st[0][1]<3.7),st)
  pg.wait_for_function("DANGLE.at()=='wait'");pg.wait_for_timeout(4500);L=log(pg);ok('modern: its riff between shots',any(x[0]=='start' and x[2]==1 and 8<x[1]<9 for x in L),L)
  tap(pg,'#home');pg.wait_for_timeout(700);L=log(pg);print('    ',L);ok('home again: theme at once',any(x[0]=='start' and x[2]==1 and x[4]=='title' for x in L))
  tap(pg,'#eV');to(pg,'vintage');pg.wait_for_timeout(500);L=log(pg);print('    ',L);ok('other rink: its own theme takes over',any(x[0]=='start' and x[2]==1 and x[5]=='vintage' for x in L) and any(x[0]=='stop' for x in L))
  n=pg.evaluate("document.querySelectorAll('script[src^=music]').length");ok('all seventeen pieces fetched',n==18,n)
  pg.touchscreen.tap(195,560);pg.wait_for_timeout(1500);L=log(pg);print('    ',L);ok('tap to start: theme fades in about a second',any(x[0]=='stop' and 1.3<x[1]<1.6 for x in L) and not any(x[0]=='start' for x in L))
  res=set()
  for i in range(6):
    pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(5200);pg.keyboard.press(' ');pg.wait_for_function("DANGLE.at()=='wait'",timeout=120000);g=pg.evaluate("document.querySelector('.look[data-era='+DANGLE.now()+'] #call b').getAttribute('aria-label')");pg.wait_for_timeout(2600);L=log(pg);st=[x for x in L if x[0]=='start']
    res.add(st[0][1] if st else 0);print('    ',g,st);ok('vintage '+g+': sting during the rush, then the riff while waiting',len(st)==2 and 2.2<st[0][1]<4 and st[0][4]=='play' and st[1][2]==1 and 7<st[1][1]<8 and st[1][4]=='wait',st)
    pg.touchscreen.tap(195,560);pg.wait_for_timeout(400);L=log(pg);ok('next shot: riff told to stop',any(x[0]=='stop' and 0.5<x[1]<0.7 for x in L),L)
  print('     stings heard',sorted(res));ok('more than one cut of the sting',len(res)>1);ok('no page errors',not pg.E,pg.E[:3])
  pg.context.close()
  # 2. first touch is a switch on the opening screen
  pg=page(b,init=INIT);two(pg);pg.wait_for_timeout(3000);tap(pg,'#hR');pg.wait_for_timeout(600);L=log(pg);print('    ',L);ok('first touch on a switch: theme starts and stays',[x[0] for x in L]==['start'] and L[0][2]==1)
  pg.context.close()
  # 3. #quiet
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);pg=c.new_page();pg.add_init_script(INIT);pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(U+'#quiet',wait_until='commit');pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()");two(pg);pg.wait_for_timeout(2500);tap(pg,"#hR");pg.wait_for_timeout(600);ok('#quiet: nothing fetched, nothing played',not log(pg) and pg.evaluate("document.querySelectorAll('script[src^=\"music/\"]').length")==0)
  # 4. the Sound switch: off on a first visit, nothing fetched; on with a tap, and the theme starts at once; off again, and it stops
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);pg=c.new_page();pg.E=[];pg.on('pageerror',lambda e:pg.E.append(str(e)[:300]));pg.add_init_script(INIT);pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(U+'#fresh',wait_until='commit');pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()");two(pg);pg.wait_for_timeout(2500)
  ok('first visit: switch off, nothing fetched',q(pg,'#sO',"e.getAttribute('aria-pressed')")=='false' and pg.evaluate("document.querySelectorAll('script[src^=\"music/\"]').length")==0 and not log(pg))
  tap(pg,'#sO');pg.wait_for_timeout(2500);L=log(pg);ok('switched on: still on the opening screen, theme starts',at(pg)=='title' and q(pg,'#sO',"e.getAttribute('aria-pressed')")=='true' and any(x[0]=='start' and x[2]==1 for x in L),L)
  tap(pg,'#sO');pg.wait_for_timeout(700);L=log(pg);ok('switched off: theme told to stop',any(x[0]=='stop' for x in L) and pg.evaluate("localStorage.getItem('dangle-sound')")=='0',L)
  pg.touchscreen.tap(195,560);pg.wait_for_timeout(1500);ok('off: a rush starts no sound',at(pg)=='play' and not [x for x in log(pg) if x[0]=='start']);ok('no page errors',not pg.E,pg.E[:2])
  print('bad',bad)
main()
