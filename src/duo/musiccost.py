# What the music costs the page's own thread: musiccost.py [OUT_DIR] [#words]
#  every piece: when it was fetched, how long turning its text into bytes took, how long the decoder took to answer (not on the page's thread) and on which screen;
#  every call of the page-wide watcher (MutationObserver) with its time, by screen; every start/stop of a sound with its time; memory of the decoded sound.
import sys,functools,threading,http.server
from playwright.sync_api import sync_playwright
O=([x for x in sys.argv[1:] if x[0]!='#']+['/home/claude/duo/out'])[0];W=''.join(x for x in sys.argv[1:] if x[0]=='#')
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=O));threading.Thread(target=srv.serve_forever,daemon=True).start()
INIT="""(()=>{const P=WebGL2RenderingContext.prototype;for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])P[f]=function(){};
 window.MC={dec:[],obs:[],snd:[],atob:[],mem:0,ctx:[]};const at=()=>window.DANGLE?.at?.()??'loading',now=()=>performance.now();
 const A=window.AudioContext;window.AudioContext=function(o){const t=now(),c=new A(o);MC.ctx.push([Math.round(t),+(now()-t).toFixed(2),c.sampleRate,c.state]);return c};window.AudioContext.prototype=A.prototype;
 const d=A.prototype.decodeAudioData;A.prototype.decodeAudioData=function(buf,ok,no){const t=now(),a=at(),n=buf.byteLength;const r=d.call(this,buf,b=>{MC.dec.push([Math.round(t),a,at(),n,+(now()-t).toFixed(0),+(t1-t).toFixed(2),b.numberOfChannels,b.sampleRate,+b.duration.toFixed(2)]);MC.mem+=b.length*b.numberOfChannels*4;ok(b)},no);const t1=now();return r};
 const ab=window.atob;window.atob=function(s){const t=now(),r=ab(s);if(s.length>20000)MC.atob.push([s.length,+(now()-t).toFixed(2),at()]);return r};
 const M=window.MutationObserver;window.MutationObserver=function(f){const st=new Error().stack,who=/music/.test(st)?'music':/shell/.test(st)?'shell':'other';return new M((L,o)=>{const t=now();f(L,o);MC.obs.push([who,at(),L.length,now()-t])})};window.MutationObserver.prototype=M.prototype;
 for(const [C,n] of [[AudioBufferSourceNode,'start'],[AudioBufferSourceNode,'stop'],[A,'createBufferSource'],[A,'createGain'],[A,'resume']]){const o=C.prototype[n];C.prototype[n]=function(...a){const t=now(),r=o.apply(this,a);MC.snd.push([n,at(),+(now()-t).toFixed(3)]);return r}}
})()"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=user-gesture-required'])
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(40000);pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script(INIT)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto(f'http://127.0.0.1:{srv.server_port}/'+W)
  pg.wait_for_function("window.DANGLE&&DANGLE.at1",polling=100);t1=pg.evaluate("DANGLE.at1");pg.wait_for_timeout(1500)
  pg.touchscreen.tap(195,640)  # the first touch starts the game (and the sound)
  try:
    for i in range(3):
      pg.wait_for_function("DANGLE.at()=='play'",polling=50);pg.wait_for_timeout(5200);pg.keyboard.press(' ');pg.wait_for_function("DANGLE.at()=='wait'",polling=100);pg.wait_for_timeout(2500);pg.touchscreen.tap(195,560)
  except Exception as e:print('STUCK in rush',i,'screen',pg.evaluate("DANGLE.at()"),str(e)[:80])
  pg.wait_for_timeout(1500);pg.tap('.look[data-on] #home');pg.wait_for_timeout(9000)
  m=pg.evaluate("MC");print('opening screen up at',t1,'ms')
  print('sound context made:',m['ctx'],' [at ms, took ms, rate, state]')
  print('pieces decoded:',len(m['dec']),' decoded sound held: %.1f MB'%(m['mem']/1048576))
  for x in m['dec']:print('   at %6d ms on screen %-7s (answer on %-7s) %6d bytes, decoder answered after %4d ms, call itself %.2f ms, %d ch %d Hz %.2f s'%tuple(x))
  print('text to bytes (atob + copy loop is the page thread): ',' '.join(f'{x[1]}ms@{x[2]}' for x in m['atob']))
  import collections;S=collections.defaultdict(lambda:[0,0,0.,0.])
  for who,at,n,ms in m['obs']:s=S[(who,at)];s[0]+=1;s[1]+=n;s[2]+=ms;s[3]=max(s[3],ms)
  print('page-wide watcher calls (who, screen): calls, records, total ms, longest ms')
  for k,v in sorted(S.items()):print('   %-6s %-8s %4d calls %5d records %7.2f ms total %6.2f ms longest'%(k+tuple(v)))
  S=collections.defaultdict(lambda:[0,0.,0.])
  for n,at,ms in m['snd']:s=S[(n,at)];s[0]+=1;s[1]+=ms;s[2]=max(s[2],ms)
  print('sound calls (which, screen): calls, total ms, longest ms')
  for k,v in sorted(S.items()):print('   %-18s %-8s %3d calls %6.2f ms total %6.3f ms longest'%(k+tuple(v)))
  b.close()
