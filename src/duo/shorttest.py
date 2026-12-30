# installed on an iPhone, the page is short by the camera's strip for a moment (first start and every reload into a new version): the loading screen must look the same short and whole
import sys,io;src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from PIL import Image
import numpy as np
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for era in('modern','vintage'):
    c=b.new_context(viewport={'width':393,'height':852},screen={'width':393,'height':852},has_touch=True,is_mobile=True,device_scale_factor=2)
    c.add_init_script(f"Object.defineProperty(navigator,'standalone',{{get:()=>true}});localStorage.setItem('dangle-era','{era}')")
    pg=c.new_page();pg.set_default_timeout(120000);pg.goto(U+'#nosw-holdload');pg.wait_for_function("window.DANGLE&&document.querySelector('#ld em')?.textContent=='98%'");pg.wait_for_timeout(600)
    f=lambda:np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB')).astype(int);D='document.documentElement.classList'
    A=f();s=A[793*2:];Image.fromarray(A.astype(np.uint8)).save(f'/tmp/m2/short_{era}.png');ok(era+': whole, the lines reach the foot',int(abs(s-s[-1,120]).max())>20 and int(abs(A[-6]-A[-6,120]).max())>20)
    pg.evaluate(D+".add('sw')");pg.wait_for_timeout(500);A=f();s=A[793*2:];ok(era+': about to reload, the foot is plain',int(abs(s-s[-1,120]).max())<=2,int(abs(s-s[-1,120]).max()))
    pg.set_viewport_size({'width':393,'height':793});pg.wait_for_timeout(400);B=f();d=abs(A[:793*2]-B).max(2)>12;ys,xs=np.where(d);ok(era+': the rest does not move when it is short',(len(ys)==0 or (ys.min()/2>170 and ys.max()/2<330)) and abs(A[:793*2]-B).mean()<1.2,len(ys));c.close()
  b.close()
print('bad',bad)
import os;os._exit(0)
