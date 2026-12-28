# the mirror through its spin, then left alone: where does it end? spin.py
from test import *
import subprocess
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  c=b.new_context(viewport=dict(width=390,height=760),has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(120000)
  pg.add_init_script("localStorage.setItem('dangle-era','modern');localStorage.setItem('dangle-two','2,'+Date.now())");pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(U);pg.wait_for_function("DANGLE.now&&DANGLE.now()&&document.querySelector('.lx')");pg.touchscreen.tap(195,570);pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(500);pg.evaluate("window.requestAnimationFrame=()=>0")
  goal="(n)=>{const s=document.querySelector('#score');s.classList.remove('hit');s.querySelector(':scope>.n').textContent=n;s.dataset.shots=n+5;[...s.querySelectorAll('#tally i')].forEach((i,k)=>i.className=k<n?'g':'');s.classList.add('hit');s.setAttribute('aria-label','n'+n)}"
  J="(()=>{const d=document.querySelector('.dish'),k=document.querySelector('.bk');return [getComputedStyle(d).transform,getComputedStyle(k).opacity,document.querySelector('.lx').className]})()"
  # interrupted by another goal at awkward moments, then left to finish
  for n,cut in enumerate((400,900,1700,0)):
    pg.evaluate(goal,n+1);pg.wait_for_timeout(cut or 2800)
  x=pg.evaluate(J);ok('mirror square on, front side, at rest',x[0] in('none','matrix(1, 0, 0, 1, 0, 0)') and x[1]=='0' and 'rest' in x[2],x)
  pg.wait_for_timeout(3000);x=pg.evaluate(J);ok('and later',x[0] in('none','matrix(1, 0, 0, 1, 0, 0)') and x[1]=='0',x)
  pg.evaluate(goal,7);pg.wait_for_timeout(50);fs=[]
  for t in(0,1500,1900,2000,2100,2200,2300,2499):
    pg.evaluate("t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})",t);f=f'/tmp/m2/sp{t}.png';pg.screenshot(path=f,clip=dict(x=268,y=0,width=122,height=94),timeout=90000);fs.append(f)
  subprocess.run(['convert',*fs,'+append','-resize','1600x','/tmp/m2/spin.png']);b.close()
