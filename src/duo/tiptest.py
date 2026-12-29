# the tips: what shows when, that they come and go by themselves, take no taps, and how each one looks (sheets: /tmp/m2/tips_ERA.jpg, the way in and out: /tmp/m2/tipmove.jpg)
import sys,io,json;src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from step import CLOCK
from PIL import Image
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for e in('modern','vintage'):
    pg=page(b,390,760,1.5,init=CLOCK+f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())");I=[];M=[]
    def run(ms,until=None):
      for i in range(int(ms/25)):
        pg.evaluate("V.step(25)")
        if until and pg.evaluate(until): return True
      return until is None
    tx=lambda:pg.evaluate("[...document.querySelectorAll('.tips:not(.out) .tip span')].map(x=>x.textContent)")
    shot=lambda:pg.screenshot(timeout=120000)
    go=lambda:pg.touchscreen.tap(195,690)
    W="DANGLE.at()=='wait'"
    pg.wait_for_timeout(500);pg.evaluate("V.start()");run(2600);ok(e+': none on the opening screen',tx()==[])
    go();ok('first rush ever',run(1500,"!!document.querySelector('.tips.rush')"))
    for k in range(5): M.append(shot());run(75)
    run(200);ok('how to dangle and shoot',tx()==['Drag to dangle','Flick up and let go to shoot'],tx());I.append(shot())
    n=0
    while tx() and n<200: run(25);n+=1
    ok('it leaves by itself',n<120,n*25+575)
    for k in range(5): M.append(shot());run(90)
    run(300);ok('and is gone',pg.evaluate("!document.querySelector('.tips')"))
    ok('result',run(9000,W));run(1500);ok('none after the first shot',tx()==[],tx())
    go();ok('second rush',run(1500,"!!document.querySelector('.tips.rush')"));run(450);ok('three moves',len(tx())==3,tx());I.append(shot());run(9000,W);run(1500);ok('none after the second',tx()==[],tx())
    pg.evaluate("DANGLE.tips.m.n=20");go();run(900);ok('no more at the start of a rush',tx()==[],tx());run(9000,W);run(1000);t=tx();ok('one between shots that fits (poked away)',t==['Too close! He\u2019ll poke it away'],t)
    go();run(75);ok('a tap for the next shot sends it off',tx()==[] and at(pg)=='play',(tx(),at(pg)));run(9000,W);run(1500);ok('not two shots running',tx()==[],tx())
    for i in pg.evaluate("DANGLE.tips.ids"):
      if i in('first','second'): continue
      pg.evaluate(f"DANGLE.tips.try('{i}','wait',9000)");run(600);I.append(shot())
      r=pg.evaluate("(()=>{const a=[...document.querySelectorAll('.tips:not(.out) .tip')].map(x=>x.getBoundingClientRect()),p=document.querySelector('.look[data-on] #picks').getBoundingClientRect();return [Math.min(...a.map(x=>x.left)),Math.max(...a.map(x=>x.right)),Math.max(...a.map(x=>x.bottom)),p.top].map(Math.round)})()");ok('  fits: '+i,r[0]>=8 and r[1]<=382 and r[2]<=r[3],r)
    m=pg.evaluate("JSON.parse(localStorage.getItem('dangle-tips'))");ok('the count is kept',m['n']>=3 and m['c']['first']==1,m)
    # once each has been seen its few times: never again
    pg.evaluate("DANGLE.tips.gone();for(const i of DANGLE.tips.ids)DANGLE.tips.m.c[i]=9;DANGLE.tips.m.n=400;DANGLE.tips.m.last=0");go();run(9000,W);run(1500);ok('all seen: never again',tx()==[],tx());ok('no errors',not pg.E,pg.E[:2])
    J=[Image.open(io.BytesIO(x)).convert('RGB').resize((273,532)) for x in I];o=Image.new('RGB',(6*278,((len(J)+5)//6)*537),'white');[o.paste(a,((k%6)*278,(k//6)*537)) for k,a in enumerate(J)];o.save(f'/tmp/m2/tips_{e}.jpg',quality=88)
    if e=='modern':
      J=[Image.open(io.BytesIO(x)).convert('RGB').crop((0,200,585,760)).resize((195,187)) for x in M];o=Image.new('RGB',(5*200,2*192),'white');[o.paste(a,((k%5)*200,(k//5)*192)) for k,a in enumerate(J)];o.save('/tmp/m2/tipmove.jpg',quality=90)
    pg.context.close()
  b.close()
print('bad',bad)
