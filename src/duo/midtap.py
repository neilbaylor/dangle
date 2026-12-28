# tap in the middle of the opening entrance: every piece frame by frame (opacity as painted incl. parents, top edge) -> jumps flagged. midtap.py [option letter or -] [ms before the tap]
import sys,subprocess;sys.path.insert(0,'/home/claude/duo')
from test import *
from step import CLOCK
K=(sys.argv+['-'])[1];AT=int((sys.argv+['','','300'])[2])
LOG="""()=>{const r=document.querySelector('.look[data-on]'),o={};const op=e=>{let v=1;for(;e&&e!=r;e=e.parentElement){const c=getComputedStyle(e);if(c.visibility=='hidden')return 0;v*=+c.opacity}return v};
for(const [k,q] of [['logo','#ui .logo'],['era','#era'],['hand','#hand'],['board','#moves'],['go','#go']]){const e=r.querySelector(q),b=e.getBoundingClientRect();o[k]=[+op(e).toFixed(3),Math.round(b.top*10)/10,Math.round(b.left*10)/10]};o.cls=r.className+('in' in r.dataset?' [in]':'');return o}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,390,760,1,init=CLOCK+"localStorage.setItem('dangle-two','2,'+Date.now());"+("history.replaceState(null,'','#title-%s')"%K if K!='-' else ''));pg.wait_for_function("document.documentElement.classList.contains('lv')");pg.wait_for_timeout(3200)
  pg.evaluate("(()=>{const r=document.querySelector('.look[data-on]');document.documentElement.classList.remove('lv');delete r.dataset.in;r.offsetWidth;r.dataset.in='';document.documentElement.classList.add('lv');r.offsetWidth;V.start()})()")
  L=[]
  for i in range(AT*60//1000): pg.evaluate("V.step()");L.append(pg.evaluate(LOG))
  pg.touchscreen.tap(195,440);n0=len(L)
  for i in range(40): pg.evaluate("V.step()");L.append(pg.evaluate(LOG))
  bad=0
  for i,l in enumerate(L):
    fl=''
    if i>1:
      for k in('logo','era','hand','board','go'):
        a,b_,c=L[i-2][k],L[i-1][k],l[k]
        # a jump: this frame's step is much bigger than the one before and after would suggest
        d1=abs(c[0]-b_[0]);d0=abs(b_[0]-a[0])
        if d1>0.2 and d1>3*d0+0.1 and i!=n0+0: fl+=f' !{k} opacity {b_[0]}->{c[0]}'
        m1=abs(c[1]-b_[1]);m0=abs(b_[1]-a[1])
        if m1>6 and m1>3*m0+3 and (b_[0]>0.05 or c[0]>0.05): fl+=f' !{k} moves {b_[1]}->{c[1]}'
    bad+=bool(fl)
    if i>=n0-3 and i<n0+34 or fl: print(f"{i:3d} {'TAP' if i==n0 else '   '} {l['cls']:22s}",' '.join(f"{k}:{l[k][0]:.2f}@{l[k][1]:.0f}" for k in('logo','era','hand','board','go')),fl)
  print('jumps',bad,pg.E);b.close()
