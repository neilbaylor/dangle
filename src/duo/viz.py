# no tip on the first two shots of a visit, however it starts: straight off, after going home, on the other rink, flipped rinks between shots. (the count of a phone that has played a lot)
import sys;src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from step import CLOCK
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,390,760,.5,init=CLOCK+"localStorage.setItem('dangle-era','modern');localStorage.setItem('dangle-two','2,'+Date.now());localStorage.setItem('dangle-tips2',JSON.stringify({n:40,last:20,c:{},d:{}}))")
  def step(n=1,ms=50):
    for _ in range(n): pg.evaluate(f"V.step({ms})")
  sh=lambda:pg.evaluate("(()=>{const e=[...document.querySelectorAll('[data-shots]')].pop();return e&&e.dataset.shots})()")
  def rush():
    pg.touchscreen.tap(195,690);t=0;w=None;on=off=blue=None
    while t<9000:
      step(1,25);t+=25;q,y=pg.evaluate("[(document.querySelector('.tips:not(.out) .tip u')||{}).textContent||'',DANGLE.eye()]")
      n=pg.evaluate("document.querySelectorAll('.tips').length")
      if q and not w: w=q;on=t
      if w and off is None and not n: off=t
      if blue is None and y[9]==0 and y[8]<17.6: blue=t
      if at(pg)=='wait' and t>800: break
    step(20);return dict(w=w,on=on,off=off,blue=blue,shots=sh())
  pg.wait_for_timeout(500);pg.evaluate("V.start()");step(52)
  for v in range(int(sys.argv[1]) if len(sys.argv)>1 else 3):
    R=[rush() for _ in range(3)];print(v,R,flush=True);ok('none on the first two, visit %d'%v,not R[0]['w'] and not R[1]['w']);ok('one on the third',bool(R[2]['w']))
    if R[2]['w']: ok('gone before the blue line',R[2]['off']<R[2]['blue'],R[2])
    pg.evaluate("DANGLE.tips.m.last-=20");pg.evaluate("[...document.querySelectorAll('.look')].filter(x=>getComputedStyle(x).visibility!='hidden').pop().querySelector('#home').click()");step(40);print('at',at(pg))
  ok('no errors',not pg.E,pg.E[:2])
print('bad',bad)
import os;os._exit(0)
