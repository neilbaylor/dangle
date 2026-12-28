# how big numbers sit in each trial lamp
from test import *
import subprocess
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);rows=[]
  for e in('modern','vintage'):
    c=b.new_context(viewport=dict(width=390,height=760),has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(120000)
    pg.add_init_script(f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto(U+'#lamp-a');pg.wait_for_function("DANGLE.now&&DANGLE.now()&&document.querySelector('.lx')");pg.touchscreen.tap(195,570);pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(500);pg.evaluate("window.requestAnimationFrame=()=>0")
    for k in'abc':
      fs=[]
      for n in(0,7,12,128,310,888):
        pg.evaluate("([k,n])=>{history.replaceState(null,'','#lamp-'+k+'-'+n);LAMPS()}",[k,n]);pg.wait_for_timeout(80);f=f'/tmp/m2/ln_{e}{k}{n}.png';pg.screenshot(path=f,clip=dict(x=268,y=0,width=122,height=94),timeout=90000);fs.append(f)
        w=pg.evaluate("(()=>{const r=document.querySelector('.lx .xn').getBoundingClientRect();return [Math.round(r.left),Math.round(r.right)]})()");print(e,k,n,w,end=' | ')
      print();o=f'/tmp/m2/lnr_{e}{k}.png';subprocess.run(['convert',*fs,'+append',o]);rows.append(o)
    if e=='modern':
      # tapping the lamp goes to the next one, plays its goal, and doesn't start or steer the game
      a=pg.evaluate("[DANGLE.at(),location.hash]");pg.touchscreen.tap(330,45);pg.wait_for_timeout(200);print(a,pg.evaluate("[DANGLE.at(),location.hash,document.querySelector('.lx').className,document.querySelector('.lx').dataset.k,document.querySelector('#lampname').textContent]"))
    c.close()
  subprocess.run(['convert',*rows,'-append','-resize','1500x','/tmp/m2/lampnum.png']);b.close()
