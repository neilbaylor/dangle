# What a sound call costs the game's own thread: python3 soundcost.py [set=2] [rushes=6]
# Every call the game makes is timed inside the page (window.SNDTIME): the first use of each kind against all later uses, and the total per rush.
# Also the engine's own clock (five times a second) is timed from outside through the page's long-task and timer records.
import sys;A=sys.argv[1:]+['2','6'];sys.argv=['x']
from soundtest import *
import statistics
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,'#sound-'+A[0],init=INIT+";window.SNDTIME=[];{const si=window.setInterval;window.TICK=[];window.setInterval=(f,ms)=>si(()=>{const t=performance.now();f();window.TICK.push([performance.now()-t,Math.round(t),window.DANGLE&&DANGLE.at&&DANGLE.at()])},ms)}")
  pg.wait_for_function("DANGLE.two()==2");pg.tap('.look[data-on] #hR');pg.wait_for_timeout(400)
  for i in range(int(A[1])):
    if i==3: # the other rink half-way
      era=pg.evaluate("DANGLE.now()");pg.tap('.look[data-on] #'+('eV' if era=='modern' else 'eM'));pg.wait_for_function(f"DANGLE.now()!='{era}'&&!document.getElementById('ring')");pg.wait_for_timeout(300)
      if pg.evaluate("DANGLE.at()")=='play': pg.keyboard.press(' ');pg.wait_for_function("DANGLE.at()=='wait'",timeout=120000)
    rush(pg,hold=[9,6,12,4.5][i%4]);pg.wait_for_timeout(400)
  T=pg.evaluate("SNDTIME");K=pg.evaluate("TICK");by={}
  for n,ms,era in T: by.setdefault(n,[]).append(ms)
  print(f'set {A[0]}: {len(T)} calls in {A[1]} rushes; every call together {sum(t[1] for t in T):.1f} ms, i.e. {sum(t[1] for t in T)/int(A[1]):.2f} ms a rush')
  print('%-8s %5s %9s %9s %9s'%('call','n','first ms','later med','later max'))
  for n,v in sorted(by.items(),key=lambda x:-len(x[1])): print('%-8s %5d %9.3f %9.3f %9.3f'%(n,len(v),v[0],statistics.median(v[1:]) if len(v)>1 else 0,max(v[1:]) if len(v)>1 else 0))
  print('longest single call: %.3f ms (%s)'%max((t[1],t[0]) for t in T))
  print('the five-a-second clock: %d turns, middle %.3f ms, the five longest:'%(len(K),statistics.median([k[0] for k in K])),sorted(K,reverse=True)[:5]);print('the five longest calls:',sorted([(round(t[1],2),t[0]) for t in T],reverse=True)[:5])
  print('errors',pg.E[:3]);b.close()
