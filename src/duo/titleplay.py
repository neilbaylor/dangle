# opening screen -> first rush (skating on to the puck) -> a shot -> next rush -> home again, one frame at a time (clock turned by hand, see step.py): what is showing and where, and how far the camera moves each frame.
# titleplay.py [OUT dir] [modern|vintage] [name for the pictures] [nofilm]   -> /tmp/m2/NAME_in.png, NAME_next.png, NAME_home.png (every 3rd frame; every 2nd for next) and the log
import sys,subprocess,json,http.server,threading,functools,math
from playwright.sync_api import sync_playwright
from step import CLOCK
a=sys.argv[1:]+['']*4;O=a[0] or '/home/claude/duo/out';E=a[1] or 'modern';NAME=a[2] or 'tp';FILM=a[3]!='nofilm'
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=O));threading.Thread(target=srv.serve_forever,daemon=True).start()
LOG="""()=>{const r=document.querySelector('.look[data-on]'),u=r.querySelector('#ui'),s=getComputedStyle(u),P={};
for(const [k,q] of [['logo','#ui h1'],['picks','#picks'],['board','#moves'],['go','#go'],['home','#home'],['score','#score']]){const e=r.querySelector(q),c=getComputedStyle(e),b=e.getBoundingClientRect(),up=k=='home'||k=='score'?1:(s.visibility=='hidden'?0:+s.opacity);
 P[k]={o:+(c.visibility=='hidden'||c.display=='none'||!b.height||!b.width?0:+c.opacity*up).toFixed(2),y:Math.round(b.top),x:Math.round(b.left),w:Math.round(b.width),lay:[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight].join()}}
return {cls:r.className.replace('look','').trim()+(u.classList.contains('again')?'+again':''),go:r.querySelector('#go').textContent,P,eye:window.DANGLE.eye?.()}}"""
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('ok  ' if c else 'FAIL',n,x)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=1);pg=c.new_page();pg.set_default_timeout(170000);ER=[]
  pg.add_init_script(CLOCK+f"localStorage.setItem('dangle-era','{E}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.on('pageerror',lambda e:ER.append(str(e)[:300]))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(f'http://127.0.0.1:{srv.server_port}/');pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()");pg.wait_for_timeout(1200)
  pg.evaluate("V.start()")
  for i in range(8): pg.evaluate("V.step()")
  def run(tag,n,act,every=3):
    L=[pg.evaluate(LOG)];fs=[]
    pg.evaluate("V.step()");L.append(pg.evaluate(LOG));act() # two frames before, so the camera's step across the tap is measured too
    for i in range(2,n+2):
      pg.evaluate("V.step()");L.append(pg.evaluate(LOG))
      if FILM and i%every==2%every:
        f=f'/tmp/m2/_{NAME}_{tag}{i:03d}.png';pg.screenshot(path=f,timeout=120000);fs.append(f)
    if fs:
      subprocess.run(['montage',*fs,'-tile','11x','-geometry','195x380+2+2','-background','#222',f'/tmp/m2/{NAME}_{tag}.png']);[subprocess.run(['rm',f]) for f in fs]
    return L
  def show(L,keys):
    for i,l in enumerate(L):
      i-=1
      if i%3 and i>2 and not (keys[0]=='go' and i<14): continue
      e=l['eye'];pre='' if not e or len(e)<10 or not e[9] else f" on the puck in {e[9]:.2f}s, {e[9]*3:.2f} m to go";print(f"  {i:3d} {round(i*16.67):4d}ms {l['cls']:12s}",' '.join(f"{k}:{l['P'][k]['o']:.2f}@{l['P'][k]['y']}" for k in keys),'' if not e else f"cam {e[0]:.2f} {e[1]:.2f} {e[2]:.2f} pitch {e[3]:.2f} fov {e[5]:.0f}"+pre)
  def cam(L,tag,lim=0.15,what='a normal frame of skating (0.15 m)'):
    E_=[l['eye'] for l in L]
    if not E_[0]: return
    st=[math.dist(E_[i][:3],E_[i-1][:3]) for i in range(1,len(E_))];ch=[abs(st[i]-st[i-1]) for i in range(1,len(st))];rot=[abs(E_[i][3]-E_[i-1][3])+abs(E_[i][4]-E_[i-1][4]) for i in range(1,len(E_))]
    print(f"  camera: furthest in one frame {max(st):.3f} m (frame {st.index(max(st))+1}), first frame {st[0]:.3f} m, biggest change from one frame to the next {max(ch):.3f} m, biggest turn in a frame {max(rot):.3f} rad, total {math.dist(E_[0][:3],E_[-1][:3]):.1f} m")
    ok(tag+': camera never changes its step by more than '+what,max(ch)<=lim,f"{max(ch):.3f}");return math.dist(E_[1][:3],E_[-1][:3])
  # ---- in
  L=run('in',105,lambda:pg.touchscreen.tap(195,640));print('title -> play');show(L,['logo','picks','board','go','home','score'])
  vis=[l for l in L if any(l['P'][k]['o']>0 for k in('logo','picks','board','go'))]
  ok('goes to play on the first frame',L[2]['cls']=='play',L[2]['cls']);ok('while anything of the opening screen shows, it is the opening layout (never the between-shots one)',all('again' not in l['cls'] and l['go']=='Tap to start' and all(l['P'][k]['lay']==L[1]['P'][k]['lay'] for k in('logo','picks','board','go')) for l in vis),f'{len(vis)} frames showing')
  ok('opening screen gone within 0.6 s',len(vis)<=37,f'{round(len(vis)*16.67)} ms');ok('nothing shows again later',all(L[i] not in vis for i in range(len(vis),len(L))))
  ok('no piece grows brighter on the way out',all(L[i]['P'][k]['o']<=L[i-1]['P'][k]['o']+.011 for i in range(1,len(L)) for k in('logo','picks','board','go')))
  cam(L,'in')
  E_=[l['eye'] for l in L]
  if E_[0] and len(E_[0])>9:
    pk=[i for i in range(2,len(L)) if E_[i][9]==0];ok('skates on to the puck: blade there 1.2 to 1.5 s after the tap',bool(pk) and 72<=pk[0]-1<=90,f'{round((pk[0]-1)*16.67) if pk else None} ms')
    ok('the puck does not move until then',all(E_[i][7:9]==E_[2][7:9] for i in range(2,pk[0]+1)),E_[2][7:9]);ok('nothing of the rush has moved until then (S.bz as at its start)',all(E_[i][6]==E_[pk[0]][6] for i in range(2,pk[0]+1)),E_[pk[0]][6])
    gap=[E_[i][2]-E_[i][8] for i in range(pk[0]-24,pk[0]+1)];ok('camera in his eyes for the last 0.4 s: the puck comes to the blade at skating speed, no jump',all(0<gap[i]-gap[i+1]<0.12 for i in range(len(gap)-1)) and abs(gap[-1]-1.82)<0.2,f'eyes to puck {gap[0]:.2f} m -> {gap[-1]:.2f} m; per frame {min(gap[i]-gap[i+1] for i in range(len(gap)-1)):.3f} to {max(gap[i]-gap[i+1] for i in range(len(gap)-1)):.3f} m')
  # ---- into the zone, a shot, the between-shots screen, and the tap for the next rush
  for i in range(300):
    pg.evaluate("V.step(1000/30)")
    if pg.evaluate("DANGLE.eye()[6]")<16: break
  pg.keyboard.press(' ')
  for i in range(400):
    pg.evaluate("V.step(1000/30)")
    if pg.evaluate("DANGLE.at()")=='wait': break
  for i in range(30): pg.evaluate("V.step()")
  L=run('next',34,lambda:pg.touchscreen.tap(195,300),2);print('between shots -> next rush');show(L,['picks','go','home','score'])
  vis=[l for l in L[2:] if l['P']['go']['o']>0 or l['P']['picks']['o']>0]
  ok('next: play on the first frame',L[2]['cls'].startswith('play'),L[2]['cls']);ok('next: while the between-shots screen is clearing it stays the between-shots layout (no logo, no board, never "Tap to start")',all('again' in l['cls'] and l['go']=='Tap for next shot' and l['P']['logo']['o']==0 and l['P']['board']['o']==0 and all(l['P'][k]['lay']==L[1]['P'][k]['lay'] for k in('picks','go') if l['P'][k]['o']>0) for l in vis),f'{len(vis)} frames')
  ok('next: screen clear within 0.3 s',len(vis)<=19,f'{round(len(vis)*16.67)} ms');ok('next: nothing of the opening screen at any frame',all(l['P']['logo']['o']==0 and l['P']['board']['o']==0 for l in L))
  E_=[l['eye'] for l in L];tot=math.dist(E_[1][:3],E_[-1][:3]);cam(L,'next',0.05*tot,f'5% of the whole move ({0.05*tot:.2f} m)')
  land=[i for i in range(2,len(L)) if abs(E_[i][2]-E_[i][6])<0.3 and abs(E_[i][1]-1.76)<0.2];ok('next: camera in his eyes within 0.5 s',bool(land) and land[0]-1<=30,f'{round((land[0]-1)*16.67) if land else None} ms');ok('next: skating on to the puck from the first frame',0<E_[3][9]<E_[2][9]<=0.85,f'{E_[2][9]:.3f} -> {E_[3][9]:.3f}')
  # ---- a few frames of play, then home
  for i in range(40): pg.evaluate("V.step()")
  L=run('home',45,lambda:pg.tap('.look[data-on] #home'));print('play -> title');show(L,['logo','picks','board','go','home','score'])
  ok('home: title on the first frame',L[2]['cls']=='title',L[2]['cls']);ok('home: opening layout from the first frame',all(l['go']=='Tap to start' and 'again' not in l['cls'] and all(l['P'][k]['lay']==L[-1]['P'][k]['lay'] for k in('logo','picks','board','go')) for l in L[2:]))
  ok('home: all there within 0.6 s',all(L[37]['P'][k]['o']>=.99 for k in('logo','picks','board','go')));E_=[l['eye'] for l in L];tot=math.dist(E_[1][:3],E_[-1][:3]);cam(L,'home',max(0.15,0.02*tot),f'a normal frame of skating, or 2% of a long move ({max(0.15,0.02*tot):.2f} m)')
  ok('no errors',not ER,ER[:3]);print('bad',bad);b.close()
import os;os._exit(0)
