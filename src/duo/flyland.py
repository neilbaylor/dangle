# the title landing in the corner, on a hand-turned clock: how bright the corner is at each step (a dip or a jump is a flicker): flyland.py [era] [OUT]
import sys;sys.path.insert(0,'/home/claude/duo')
from test import *
import io,subprocess
from PIL import Image,ImageStat,ImageChops
E=sys.argv[1] if len(sys.argv)>1 else 'modern';O=sys.argv[2] if len(sys.argv)>2 else '/tmp/m2/land.png'
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,390,760,2,init=f"localStorage.setItem('dangle-era','{E}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.wait_for_timeout(3500)
  pg.add_style_tag(content='canvas,#vig,#edge,.look>img{visibility:hidden!important}body,.look{background:#1c2c3c!important}')
  pg.evaluate("""()=>{window.setTimeout=(f,ms)=>{(window.TM??=[]).push([f,ms]);return 1};window.HOLD=setInterval(()=>0,1e9)}""")
  pg.evaluate("()=>{const r=document.querySelector('.look[data-on]');const e=t=>r.querySelector('#c').dispatchEvent(new PointerEvent(t,{pointerId:5,clientX:195,clientY:560,bubbles:true}));e('pointerdown');e('pointerup')}");pg.evaluate("document.getAnimations().forEach(a=>a.pause())");pg.wait_for_timeout(200)
  fs=[];last=None
  for t in list(range(380,700,15)):
    pg.evaluate("t=>document.getAnimations().forEach(a=>{try{a.pause();a.currentTime=t}catch(e){}})",t);pg.wait_for_timeout(60)
    im=Image.open(io.BytesIO(pg.screenshot(clip=dict(x=0,y=0,width=160,height=76),timeout=120000))).convert('RGB');d=0 if last is None else sum(ImageStat.Stat(ImageChops.difference(im,last)).mean)/3;last=im
    print(t,'ms  brightness %.2f  change %.2f'%(sum(ImageStat.Stat(im).mean)/3,d));f=f'/tmp/m2/ld{t}.png';im.save(f);fs.append(f)
  subprocess.run(['montage',*fs,'-tile','7x','-geometry','+3+3',O]);b.close()
