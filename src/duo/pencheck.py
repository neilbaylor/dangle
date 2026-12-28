# the written title (#title-b), checked in pictures: pencheck.py [modern|vintage] [WxH]
# every 20 ms of the writing: nothing that has appeared ever goes again (no flicker), no part of the logo shows far from where the pen has been, and at the end the picture
# through the mask is the same as with the mask taken off (so nothing pops when shell.js removes it).
import sys;sys.path.insert(0,'/home/claude/duo')
from test import *
from tfilm import AGAIN,SET
import numpy as np,cv2,json
a=sys.argv[1:]+['','']; E=a[0] or 'modern';W,H=map(int,(a[1] or '390x760').split('x'));DUR=json.load(open('/home/claude/duo/tips/pen.json'))['dur']
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,W,H,2,init="localStorage.setItem('dangle-era','%s');localStorage.setItem('dangle-two','2,'+Date.now());history.replaceState(null,'','#title-b')"%E)
  pg.wait_for_function("document.documentElement.classList.contains('lv')");pg.wait_for_timeout(2900);pg.add_style_tag(content='canvas,.still,#vig,#edge,#picks,#moves,#go,.pk{visibility:hidden!important}.look{background:#808080!important}');pg.evaluate(AGAIN)
  r=pg.evaluate("(()=>{const r=document.querySelector('.look[data-on] #ui h1').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()");clip=dict(x=max(0,r[0]-12),y=max(0,r[1]-8),width=min(W,r[2]+24),height=r[3]+30)
  def shot(t):
    pg.evaluate(SET,[t,0]);return cv2.imdecode(np.frombuffer(pg.screenshot(clip=clip,timeout=90000),np.uint8),1).astype(int)
  end=shot(9000);pg.evaluate("document.querySelector('.look[data-on] #ui .wr').removeAttribute('mask')");bare=shot(9000);pg.evaluate("document.querySelector('.look[data-on] #ui .wr').setAttribute('mask','url(#pen)')")
  pg.evaluate("(()=>{const r=document.createElementNS('http://www.w3.org/2000/svg','rect');for(const [k,v] of [['x',-200],['y',-1000],['width',4000],['height',1800],['fill','#fff'],['id','tmpw']])r.setAttribute(k,v);document.getElementById('pen').append(r)})()");white=shot(9000);pg.evaluate("document.getElementById('tmpw').remove()")
  dw=np.abs(white-bare).max(2);print('   (through an all-white mask against no mask: %d pixels differ, largest %d: what masking alone does in this browser)'%(int((dw>2).sum()),int(dw.max())));dm=np.abs(end-white).max(2);print('   (the pen at its end against an all-white mask: %d pixels differ, largest %d)'%(int((dm>2).sum()),int(dm.max())))
  d=np.abs(end-bare).max(2);ok('written to the end, the title is the same picture as with no mask (but for a few edge pixels by under a tenth: drawing through any mask does that here)',int((d>2).sum())<400 and d.max()<26,f'{int((d>2).sum())} pixels differ (largest {int(d.max())} of 255)')
  ink=np.abs(bare-128).max(2)>6;prev=np.zeros(ink.shape,bool);was=prev;lost=0;worst=0;ts=list(range(0,int(DUR*1000)+80,20));xs=[];grew=[]
  for t in ts:
    f=shot(t);on=(np.abs(f-128).max(2)>6);strong=(np.abs(f-128).max(2)>40) # showing at all; showing plainly (not just the soft shadow's edge)
    gone=int((prev&~on).sum());lost+=gone;worst=max(worst,gone);new=on&~was;was=on;prev=strong
    if new.any():
      ys,xx=np.nonzero(new);xs.append((t,int(xx.min()),int(xx.max())))
    grew.append(int(on.sum()))
  ok('nothing that has appeared goes away again (no flicker)',lost==0,f'{lost} pixel-frames lost, worst frame {worst}')
  ok('it grows at every step until done',all(grew[i]>=grew[i-1] for i in range(1,len(grew))) and grew[-1]>=int(ink.sum()*.995),f'{grew[0]} -> {grew[-1]} of {int(ink.sum())} pixels')
  print('  where new pixels appear (ms: leftmost to rightmost new pixel, as a share of the width):');w=ink.shape[1]
  print('  '+'  '.join(f'{t}:{a/w:.2f}-{b_/w:.2f}' for t,a,b_ in xs))
  far=[(t,a,b_) for t,a,b_ in xs if (b_-a)/w>0.45 and t<DUR*1000-420];ok('new pixels in any one step stay in one neighbourhood (under 45% of the width) until the line under the word',not far,far[:5])
  b.close()
import test;print('bad',test.bad)
