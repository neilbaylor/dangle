# a rush with a tip starts from further back at the usual pace: an even skate up, and the tip is gone before the blue line
src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from step import CLOCK
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for era in('modern','vintage'):
    pg=page(b,390,760,.5,init=CLOCK+f"localStorage.setItem('dangle-era','{era}');localStorage.setItem('dangle-two','2,'+Date.now());localStorage.setItem('dangle-tips2',JSON.stringify({{n:40,last:20,c:{{}},d:{{}}}}))");pg.wait_for_timeout(500);pg.evaluate("V.start()")
    st=lambda n,ms=50:[pg.evaluate(f"V.step({ms})") for _ in range(n)];st(52)
    for r in range(3):
      pg.touchscreen.tap(195,690);t=0;Z=[];on=off=None
      while t<9000:
        st(1,25);t+=25;w,n,y=pg.evaluate("[!!document.querySelector('.tips:not(.out)'),document.querySelectorAll('.tips').length,DANGLE.eye()]");Z.append((t,y[8]))
        if w and not on: on=t
        if on and not off and not n: off=t
        if at(pg)=='wait' and t>800: break
        if r==2 and off and y[9]==0 and y[8]<17.6: break
      if r==2:
        blue=next((q for q,z in Z if z<17.6),None);v=[(round(Z[i][0]/1000,2),round((Z[i-4][1]-Z[i][1])/.1,1)) for i in range(8,min(len(Z),110),6)];print(era,'tip',on,'to',off,'blue line',blue,'\n  pace m/s',v);ok(era+': gone before the blue line',off and blue and off<=blue,(off,blue))
      else: st(20)
    ok('no errors',not pg.E,pg.E[:2]);pg.context.close()
print('bad',bad,flush=True)
import os;os._exit(0)
