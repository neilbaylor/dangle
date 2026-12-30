# the tips: one at a time at centre ice, a short wait there, gone before the blue line, spread out, and never again once seen (sheet of all of them: /tmp/m2/tips_ERA.jpg, one from start to end: /tmp/m2/tipline.jpg)
import sys,io,json;src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from step import CLOCK
from PIL import Image,ImageDraw
ERAS=sys.argv[1].split(',') if len(sys.argv)>1 else ['modern','vintage']
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for e in ERAS:
    pg=page(b,390,760,1.5,init=CLOCK+f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())");I=[];M=[]
    tx=lambda:pg.evaluate("[...document.querySelectorAll('.tips:not(.out) .tip u')].map(x=>x.textContent)")
    any_=lambda:pg.evaluate("document.querySelectorAll('.tips').length");shot=lambda:pg.screenshot(timeout=120000);z=lambda:pg.evaluate("DANGLE.eye()")
    def step(n=1,ms=25):
      for _ in range(n): pg.evaluate(f"V.step({ms})")
    def rush(film=False):
      # one rush, from the tap to the result: the words that showed, when they came and went, when he moved off and when the puck crossed the blue line
      pg.touchscreen.tap(195,690);t=0;r=dict(w=[],on=None,off=None,go=None,blue=None);p0=None;most=0
      while t<9000:
        step();t+=25;a=tx();n=any_();y=z();most=max(most,n)
        if a and a not in r['w']: r['w'].append(a);r['on']=t
        if r['on'] and r['off'] is None and not n: r['off']=t
        p0=y[9] if p0 is None else p0
        if r['go'] is None and y[9]<p0-.02: r['go']=t
        if r['blue'] is None and y[9]==0 and y[8]<17.6: r['blue']=t
        if film and t%200==0 and t<=3800: M.append((t,shot()))
        if at(pg)=='wait': break
      r['most']=most;step(20);return r
    pg.wait_for_timeout(500);pg.evaluate("V.start()");step(104);ok(e+': none on the opening screen',tx()==[])
    got=[]
    for k in range(1,9):
      r=rush(k==3 and e=='modern');got.append(r['w'][0][0] if r['w'] else '');print('    rush',k,r)
      if r['w']: ok('  one at a time, he keeps skating, gone before the blue line',r['most']==1 and len(r['w'])==1 and r['off']<r['blue'] and r['go']<200,(r['go'],r['off'],r['blue']))
      ok('  none after the shot',tx()==[])
    ok('spread out',got[2]!='' and all(not x or i in (2,4,7) for i,x in enumerate(got)),got)
    ok('about the shot before (poked away, no shot)',got[2] in ('Flick up and let go to shoot','Drag side to side to dangle'),got)
    pg.evaluate("DANGLE.tips.m.n=40;DANGLE.tips.m.last=30;DANGLE.tips.m.g=2");r=rush();ok('later on one that fits',len(r['w'])==1,r['w']);r=rush();ok('not two rushes running',not r['w'],r['w'])
    for i in pg.evaluate("DANGLE.tips.ids"):
      pg.evaluate(f"DANGLE.tips.try('{i}',9000)");step(16);I.append(shot());q=pg.evaluate("(()=>{const a=document.querySelector('.tips:not(.out) .tip').getBoundingClientRect();return [a.left,a.right,a.top,a.bottom].map(Math.round)})()");ok('  fits: '+i,q[0]>=8 and q[1]<=382,q)
    pg.evaluate("DANGLE.tips.gone();for(const i of DANGLE.tips.ids)DANGLE.tips.m.c[i]=9;DANGLE.tips.m.n=500;DANGLE.tips.m.last=480");r=rush();ok('played a lot: a long way apart',not r['w'],r);pg.evaluate('DANGLE.tips.m.n=540;DANGLE.tips.m.last=480');r=rush();ok('but never gone for good',len(r['w'])==1,r['w']);ok('no errors',not pg.E,pg.E[:2])
    J=[Image.open(io.BytesIO(x)).convert('RGB').resize((273,532)).crop((0,0,273,300)) for x in I];o=Image.new('RGB',(6*278,2*305),'white');[o.paste(a,((k%6)*278,(k//6)*305)) for k,a in enumerate(J)];o.save(f'/tmp/m2/tips_{e}.jpg',quality=90)
    if M:
      o=Image.new('RGB',(10*186,2*364),'white')
      for k,(t,x) in enumerate(M[:20]): a=Image.open(io.BytesIO(x)).convert('RGB').resize((183,357));ImageDraw.Draw(a).text((3,345),f'{t/1000:.1f}s',fill='red');o.paste(a,((k%10)*186,(k//10)*361))
      o.save('/tmp/m2/tipline.jpg',quality=90)
    pg.context.close()
  b.close()
print('bad',bad)
