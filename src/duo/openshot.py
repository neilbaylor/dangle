# the opening screen in both looks and four sizes: openshot.py OUT [ms into the drawing]
from test import *
import subprocess
T=int(sys.argv[2]) if len(sys.argv)>2 else 7500
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);fs=[]
  for w,h,e in((390,760,'modern'),(390,760,'vintage'),(390,664,'modern'),(320,568,'vintage'),(430,860,'modern'),(844,390,'vintage')):
    pg=page(b,w,h,2,init=f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.wait_for_timeout(900)
    pg.evaluate("t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})",T);f=f'/tmp/m2/op{len(fs)}.png';pg.screenshot(path=f,timeout=90000);subprocess.run(['convert',f,'-resize','x1000',f]);fs.append(f)
    r=pg.evaluate("['picks','go','moves'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom)]})");ok(f'{w}x{h}',r[0][1]<=r[1][0]+8 and r[2][1]<=h,r);pg.context.close()
  b.close()
subprocess.run(['convert',*fs,'+append','-resize','2000x',sys.argv[1]])
