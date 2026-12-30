# the savings for slow devices come on by themselves where frames come late, are remembered, and stay off on a quick phone
src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from step import CLOCK
def run(b,init,late,rushes=3):
  pg=page(b,390,760,.5,init=CLOCK+"localStorage.setItem('dangle-two','2,'+Date.now());"+init);pg.wait_for_timeout(400);pg.evaluate("V.start()");k=[0]
  def go(n):
    for _ in range(n): k[0]+=1;pg.evaluate(f"V.step({22.2222 if late and k[0]%late==0 else 11.1111})")
  go(200);first=pg.evaluate("[DANGLESLOW.l,DANGLESLOW.ice,document.querySelector('.look[data-on] canvas').getContext('webgl2').getContextAttributes().antialias]")
  pg.evaluate(f'DANGLESLOW.n=700;DANGLESLOW.late={60 if late else 20}') # most of a round already played
  for _ in range(rushes):
    pg.touchscreen.tap(195,690);go(260)
    for _ in range(300):
      if at(pg)=='wait': break
      go(4)
    go(30)
  r=pg.evaluate("[DANGLESLOW.l,DANGLESLOW.ice,DANGLESLOW.n,DANGLESLOW.late,localStorage.getItem('dangle-slow')]");e=pg.E[:2];pg.context.close();return first,r,e
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  f,r,e=run(b,'',0);ok('a quick phone: step 0, edges smooth, nothing noted',f==[0,False,True] and r[0]==0 and not r[4] and r[3]<20 and not e,(f,r,e))
  f,r,e=run(b,"localStorage.setItem('dangle-slow','{\"l\":1,\"w\":4}');",8);ok('one in eight late at step 1: step 2, the ice changes during the visit',f==[1,False,True] and r[0]==2 and r[1] and '"l":2' in r[4] and not e,(f,r,e))
  f,r,e=run(b,"localStorage.setItem('dangle-slow','{\"l\":2,\"w\":4,\"good\":3}');",0);ok('smooth at step 2: back to 1, the ice whole again',f==[2,True,True] and r[0]==1 and not r[1] and not e,(f,r,e))
  f,r,e=run(b,"localStorage.setItem('dangle-slow',Date.now());",0,1);ok('noted under 0.30: opens at step 4, no edge smoothing',f==[4,True,False] and not e,(f,r,e));b.close()
print('bad',bad,flush=True)
import os;os._exit(0)
