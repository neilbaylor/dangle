# the between-shots screen coming up, frame by frame on a hand-turned clock, then a tap mid-entrance: wfilm.py [era] -> /tmp/m2/wf_ERA.jpg + log
import sys,subprocess;sys.path.insert(0,'/home/claude/duo')
from test import *
from step import CLOCK
E=(sys.argv+['modern'])[1]
LOG="""()=>{const r=document.querySelector('.look[data-on]'),u=r.querySelector('#ui'),s=getComputedStyle(u),o={};for(const k of ['picks','go']){const e=r.querySelector('#'+k),c=getComputedStyle(e),b=e.getBoundingClientRect();o[k]=[(+c.opacity*+s.opacity).toFixed(2),Math.round(b.top*10)/10,c.animationName]};return [r.className+' '+u.className,o.picks.join(' '),o.go.join(' ')].join(' | ')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,390,760,1,init=CLOCK+f"localStorage.setItem('dangle-era','{E}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.wait_for_timeout(1500)
  pg.evaluate("V.start()")
  for i in range(8): pg.evaluate("V.step()")
  pg.touchscreen.tap(195,640)
  for i in range(400):
    pg.evaluate("V.step(1000/30)")
    if pg.evaluate("DANGLE.eye()[6]")<16: break
  pg.keyboard.press(' ')
  for i in range(600):
    pg.evaluate("V.step(1000/60)")
    if pg.evaluate("DANGLE.at()")=='wait': break
  fs=[];print('wait at step',i)
  def shot(n):
    f=f'/tmp/m2/_wf{n:03d}.png';pg.screenshot(path=f,timeout=120000,clip=dict(x=0,y=380,width=390,height=380));subprocess.run(['convert',f,'-resize','50%',f]);fs.append(f)
  for n in range(0,30):
    print(n,round(n*16.67),pg.evaluate(LOG))
    if n%2==0: shot(n)
    pg.evaluate("V.step()")
  subprocess.run(['montage',*fs,'-tile','15x','-geometry','+2+2','-background','#222',f'/tmp/m2/wf_{E}.jpg']);[subprocess.run(['rm',f]) for f in fs];fs=[]
  # next shot, and this time a tap 100 ms after the screen comes up
  for i in range(40): pg.evaluate("V.step()")
  pg.touchscreen.tap(195,300)
  for i in range(400):
    pg.evaluate("V.step(1000/30)")
    if pg.evaluate("DANGLE.eye()[6]")<16: break
  pg.keyboard.press(' ')
  for i in range(600):
    pg.evaluate("V.step(1000/60)")
    if pg.evaluate("DANGLE.at()")=='wait': break
  for n in range(6): pg.evaluate("V.step()")
  print('tap mid-entrance');print(' before',pg.evaluate(LOG));pg.touchscreen.tap(195,300)
  for n in range(16):
    pg.evaluate("V.step()");print(n,pg.evaluate(LOG))
    if n%2==0: shot(100+n)
  subprocess.run(['montage',*fs,'-tile','15x','-geometry','+2+2','-background','#222',f'/tmp/m2/wf_{E}_tap.jpg']);[subprocess.run(['rm',f]) for f in fs]
  print(pg.E);b.close()
