# films each trial lamp in the real page: goal animation at set moments. lampshot.py
from test import *
import subprocess
S=(0,130,300,700,1200,1900,2700,3900)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  rows=[]
  for e in('modern','vintage'):
    c=b.new_context(viewport=dict(width=390,height=760),has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(120000);E=[];pg.on('pageerror',lambda x:E.append(str(x)[:300]))
    pg.add_init_script(f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto(U+'#lamp-a');pg.wait_for_function("DANGLE.now&&DANGLE.now()&&document.querySelector('.lx')");pg.touchscreen.tap(195,570);pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(600)
    # freeze the game itself, only the counter is looked at
    pg.evaluate("window.requestAnimationFrame=()=>0");pg.wait_for_timeout(300)
    pg.add_style_tag(content='*{transition:none!important}')
    for k in'abc':
      pg.evaluate("k=>{history.replaceState(null,'','#lamp-'+k);LAMPS();const s=document.querySelector('#score');s.classList.remove('hit');s.querySelector(':scope>.n').textContent='7';[...s.querySelectorAll('#tally i')].forEach((i,n)=>i.className=['s','g','g','',''][n]);s.setAttribute('aria-label','x'+k)}",k);pg.wait_for_timeout(150)
      pg.evaluate("()=>{const s=document.querySelector('#score');s.querySelector(':scope>.n').textContent='8';s.querySelectorAll('#tally i')[3].className='g';s.classList.add('hit');s.setAttribute('aria-label','y'+Math.random())}");pg.wait_for_timeout(60)
      print(e,k,pg.evaluate("[document.querySelector('.lx').className,document.querySelector('.lx .num .xn').textContent,document.getAnimations().length]"))
      fs=[]
      for t in S:
        pg.evaluate("t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})",t);f=f'/tmp/m2/ls_{e}{k}{t}.png';pg.screenshot(path=f,clip=dict(x=258,y=0,width=132,height=96),timeout=90000);fs.append(f)
      o=f'/tmp/m2/lr_{e}{k}.png';subprocess.run(['convert',*fs,'+append',o]);rows.append(o)
      pg.evaluate("document.querySelector('.lx').classList.remove('go','roll')")
    print(E);c.close()
  subprocess.run(['convert',*rows,'-append','-resize','1900x','/tmp/m2/lampfilm.png']);b.close()
