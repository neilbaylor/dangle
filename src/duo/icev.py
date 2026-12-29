import sys;src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from step import CLOCK
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,390,760,2,init=CLOCK+"localStorage.setItem('dangle-era','modern');localStorage.setItem('dangle-two','2,'+Date.now())") if 'page' in globals() else None
  pg.wait_for_timeout(500);pg.evaluate("V.start()");pg.evaluate("V.step(40)")
  pg.touchscreen.tap(195,640) if 0 else pg.mouse.click(195,690)
  for i in range(400):
    pg.evaluate("V.step(1000/60)")
    if at(pg)=='play': break
  o=[]
  for k in range(4):
    for j in range(9 if k else 2): pg.evaluate("V.step(1000/60)")
    f=f'/tmp/m2/ice_{sys.argv[1]}_{k}.png';pg.screenshot(path=f,timeout=120000)
  b.close()
import os;os._exit(0)
