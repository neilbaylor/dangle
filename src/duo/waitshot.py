# the between-shots screen in both looks and sizes: waitshot.py OUT
import sys,subprocess
from test import *
fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for i,(w,h,e) in enumerate(((390,760,'modern'),(390,760,'vintage'),(320,568,'modern'),(430,932,'vintage'),(844,390,'modern'))):
    pg=page(b,w,h,1.5,init=f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())")
    if era(pg)!=e: tap(pg,'#eV' if e=='vintage' else '#eM');to(pg,e)
    pg.touchscreen.tap(w//2,int(h*.75));pg.wait_for_function("DANGLE.at()=='wait'",timeout=120000);pg.wait_for_timeout(1500);f=f'/tmp/m2/ws{i}.png';pg.screenshot(path=f,timeout=90000);subprocess.run(['convert',f,'-resize','x760',f]);fs.append(f);pg.context.close()
  b.close()
subprocess.run(['convert',*fs,'+append','-resize','2000x',sys.argv[1]])
